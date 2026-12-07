"""Tenant-owned detector snapshots; never called from the educational score transaction."""
from collections import Counter
import re
from fastapi import HTTPException
from sqlalchemy import select
from core.security import audit, owned, public, scoped
from detector.inference import ArtifactError, LIMITATIONS, digest, load_bundle, message_input, metrics, predict
from models import Assignment, Campaign, DetectorEvaluation, DetectorPrediction, Exercise, Scenario, ScenarioLabelReview
from services.simulation import scenarios_for, owned_assignment


def bundle_required():
    try:
        return load_bundle()
    except ArtifactError:
        raise HTTPException(503, 'Offline detector unavailable. Saved learning results are unchanged.')


def status():
    try:
        bundle = load_bundle()
        model = bundle['model.json']
        return {'available': True, 'model_version': model['version'], 'model_digest': bundle['manifest']['files']['model.json'],
                'threshold': model['threshold'], 'dataset_version': model['dataset_version'], 'rules_version': 'lexical-bypass-v1',
                'languages': ['en', 'ur'], 'score_description': 'Uncalibrated model score, not reliable confidence',
                'packaged_benchmark': bundle['evaluation.json'], 'limitations': LIMITATIONS}
    except ArtifactError:
        return {'available': False, 'reason': 'Packaged offline detector is missing or invalid.', 'limitations': LIMITATIONS}


def scenario_digest(scenario):
    return digest({'version': scenario.version, 'family': scenario.family_id, 'suspicious': scenario.suspicious, 'variants': scenario.variants})


def valid_review(review, scenario):
    return review and review.language in scenario.variants and review.notice_version == 'detector-review-v1' and review.reviewer_id != scenario.author_id and review.scenario_version == scenario.version and review.version_digest == scenario_digest(scenario) and review.input_digest == digest(message_input(scenario.variants[review.language]['baseline'])) and review.label == ('suspicious' if scenario.suspicious else 'legitimate')


def review_scenario(db, user, scenario_id, payload):
    scenario = owned(db, Scenario, scenario_id, user)
    if user.id == scenario.author_id:
        raise HTTPException(403, 'An administrator other than the author must attest the label and language.')
    if scenario.status != 'approved' or not payload.confirmed:
        raise HTTPException(409, 'Explicit label/language review of an approved immutable version is required.')
    if payload.label != ('suspicious' if scenario.suspicious else 'legitimate'):
        raise HTTPException(409, 'The reviewed label differs from the authored label. Create and approve a scenario revision.')
    existing = db.scalar(scoped(db, ScenarioLabelReview, user.organization_id).where(ScenarioLabelReview.scenario_id == scenario.id, ScenarioLabelReview.language == payload.language))
    if existing:
        if not valid_review(existing, scenario):
            raise HTTPException(409, 'The immutable review no longer matches this version.')
        return public(existing)
    review = ScenarioLabelReview(organization_id=user.organization_id, scenario_id=scenario.id, reviewer_id=user.id,
                                 family_id=scenario.family_id, scenario_version=scenario.version, language=payload.language, label=payload.label,
                                 input_digest=digest(message_input(scenario.variants[payload.language]['baseline'])), version_digest=scenario_digest(scenario))
    db.add(review); db.flush()
    audit(db, user, 'detector.label_reviewed', scenario.id, {'review_id': review.id, 'language': review.language, 'version': scenario.version, 'notice': review.notice_version})
    return public(review)


def eligible(exercise, assignment):
    return exercise.status == 'completed' and assignment.consent == 'granted' and exercise.result is not None


def learner_context(db, user, exercise_id):
    exercise = owned(db, Exercise, exercise_id, user)
    assignment = owned_assignment(db, exercise.assignment_id, user)
    if not eligible(exercise, assignment):
        raise HTTPException(409, 'Local comparisons require a completed assessment and consent that remains granted.')
    return exercise, assignment


def comparison(row, exercise):
    item = next((i for i in exercise.result['items'] if i['scenario_id'] == row.scenario_id), None)
    label = 'suspicious' if item and item['reported'] else 'legitimate' if item and item['classified'] else None
    return {**public(row), 'learner_decision': label, 'learner_evidence': item['evidence'] if item else [],
            'subject': item['subject'] if item else '', 'policy': item['policy'] if item else None,
            'disagreement': label != row.predicted_label if label else None,
            'model_matches_authored_label': row.predicted_label == row.ground_truth['label'],
            'rules_matches_authored_label': row.rules_label == row.ground_truth['label']}


def analyze_exercise(db, user, exercise, assignment, bundle):
    if not eligible(exercise, assignment):
        raise HTTPException(409, 'Completed assessment and current consent are required.')
    model = bundle['model.json']
    existing = list(db.scalars(scoped(db, DetectorPrediction, user.organization_id).where(DetectorPrediction.exercise_id == exercise.id, DetectorPrediction.model_version == model['version'])))
    by_scenario = {p.scenario_id: p for p in existing}
    created = 0
    for scenario in scenarios_for(db, assignment):
        message = message_input(scenario.variants[exercise.language][exercise.phase])
        if scenario.id in by_scenario:
            old = by_scenario[scenario.id]
            if old.model_digest != bundle['manifest']['files']['model.json'] or old.input_digest != digest(message):
                raise HTTPException(409, 'A saved model version/input changed. Install a newly versioned artifact; existing snapshots remain immutable.')
            continue
        result = predict(message, bundle)
        review = db.scalar(scoped(db, ScenarioLabelReview, user.organization_id).where(ScenarioLabelReview.scenario_id == scenario.id, ScenarioLabelReview.language == exercise.language))
        reviewed = bool(valid_review(review, scenario))
        truth = {'label': 'suspicious' if scenario.suspicious else 'legitimate', 'provenance': 'operator-attested' if reviewed else 'scenario-author; not independently label-reviewed',
                 'scenario_version': scenario.version, 'family_id': scenario.family_id, 'version_digest': scenario_digest(scenario),
                 'review_id': review.id if reviewed else None, 'review_language': review.language if reviewed else None,
                 'review_scope': 'immutable language variants; benchmark uses baseline only' if reviewed else None}
        baseline = result.pop('rules')
        row = DetectorPrediction(organization_id=user.organization_id, exercise_id=exercise.id, assignment_id=assignment.id,
                                 scenario_id=scenario.id, language=exercise.language, phase=exercise.phase, **result,
                                 rules_version=baseline['version'], rules_label=baseline['label'], rules_signals=baseline['signals'], ground_truth=truth)
        db.add(row); created += 1
    db.flush()
    audit(db, user, 'detector.analysis_requested', exercise.id, {'created': created, 'model_version': model['version']})
    return created


def session_results(db, user, exercise, assignment):
    rows = list(db.scalars(scoped(db, DetectorPrediction, user.organization_id).where(DetectorPrediction.exercise_id == exercise.id).order_by(DetectorPrediction.created_at, DetectorPrediction.id)))
    return {'exercise_id': exercise.id, 'predictions': [comparison(row, exercise) for row in rows],
            'limitations': LIMITATIONS, 'educational_score_unchanged': exercise.result['score']}


def campaign_exercises(db, user, campaign_id):
    owned(db, Campaign, campaign_id, user)
    assignments = list(db.scalars(scoped(db, Assignment, user.organization_id).where(Assignment.campaign_id == str(campaign_id))))
    by_id = {a.id: a for a in assignments}
    exercises = list(db.scalars(scoped(db, Exercise, user.organization_id).where(Exercise.assignment_id.in_(by_id)).order_by(Exercise.created_at, Exercise.id)))
    return by_id, [e for e in exercises if eligible(e, by_id[e.assignment_id])]


def campaign_results(db, user, campaign_id, offset=0, limit=100):
    assignments, exercises = campaign_exercises(db, user, campaign_id)
    return {'campaign_id': str(campaign_id), **observations_summary(db, user, assignments, exercises, offset, limit)}


def observations_summary(db, user, assignments, exercises, offset=0, limit=None):
    by_assignment = assignments if isinstance(assignments, dict) else {a.id: a for a in assignments}
    exercises = [e for e in exercises if eligible(e, by_assignment[e.assignment_id])]
    by_id = {e.id: e for e in exercises}
    rows = list(db.scalars(scoped(db, DetectorPrediction, user.organization_id).where(DetectorPrediction.exercise_id.in_(by_id)).order_by(DetectorPrediction.created_at, DetectorPrediction.id)))
    current = status()
    version = current.get('model_version')
    current_rows = [row for row in rows if row.model_version == version and row.model_digest == current.get('model_digest')]
    observations = []
    for row in current_rows:
        observations.append(comparison(row, by_id[row.exercise_id]))
    truth = [row.ground_truth['label'] for row in current_rows]
    return {'eligible_exercises': len(exercises), 'analyzed_exercises': len({r.exercise_id for r in current_rows}),
            'eligible_messages': sum(len(e.result['items']) for e in exercises), 'analyzed_messages': len(current_rows),
            'total_saved_predictions': len(rows), 'offset': offset, 'limit': limit, 'total': len(rows),
            'predictions': [comparison(row, by_id[row.exercise_id]) for row in rows[offset:offset + limit if limit is not None else None]],
            'model_version': version, 'model_digest': current.get('model_digest'),
            'disagreements': sum(item['disagreement'] is True for item in observations),
            'model': metrics(truth, [row.predicted_label for row in current_rows]) if truth else None,
            'rules': metrics(truth, [row.rules_label for row in current_rows]) if truth else None,
            'limitations': LIMITATIONS + ['Campaign confusion counts use authored labels and repeated exposures; they are descriptive, not independent validation.']}


def analyze_campaign(db, user, campaign_id, limit):
    bundle = bundle_required()
    assignments, exercises = campaign_exercises(db, user, campaign_id)
    model = bundle['model.json']
    processed, created = 0, 0
    for exercise in exercises:
        existing = list(db.scalars(scoped(db, DetectorPrediction, user.organization_id).where(DetectorPrediction.exercise_id == exercise.id, DetectorPrediction.model_version == model['version'])))
        if len(existing) == len(exercise.result['items']) and all(p.model_digest == bundle['manifest']['files']['model.json'] for p in existing):
            continue
        created += analyze_exercise(db, user, exercise, assignments[exercise.assignment_id], bundle)
        processed += 1
        if processed >= limit:
            break
    audit(db, user, 'detector.campaign_analysis', str(campaign_id), {'processed_exercises': processed, 'created_predictions': created, 'model_version': model['version']})
    return {'processed_exercises': processed, 'created_predictions': created, 'batch_limit': limit}


def persist_evaluation(db, user, kind, dataset_version, dataset_digest, provenance, counts, evaluated, limitations, bundle):
    model = bundle['model.json']
    existing = db.scalar(scoped(db, DetectorEvaluation, user.organization_id).where(DetectorEvaluation.kind == kind, DetectorEvaluation.model_digest == bundle['manifest']['files']['model.json'], DetectorEvaluation.dataset_digest == dataset_digest))
    if existing:
        return public(existing)
    row = DetectorEvaluation(organization_id=user.organization_id, kind=kind, model_version=model['version'], model_digest=bundle['manifest']['files']['model.json'],
                             threshold=model['threshold'], dataset_version=dataset_version, dataset_digest=dataset_digest,
                             provenance=provenance, counts=counts, metrics=evaluated, limitations=limitations)
    db.add(row); db.flush()
    audit(db, user, 'detector.evaluation_saved', row.id, {'kind': kind, 'dataset_digest': dataset_digest, 'model_version': model['version']})
    return public(row)


def initialize(db, user):
    bundle = bundle_required()
    evaluation = bundle['evaluation.json']
    return persist_evaluation(db, user, 'synthetic', evaluation['dataset_version'], digest(evaluation['test_provenance']),
                              evaluation, {'families': evaluation['family_counts'], 'messages': evaluation['message_counts']},
                              {'overall': evaluation['overall'], 'languages': evaluation['languages'], 'sufficient': True}, evaluation['limitations'], bundle)


def normalized_tokens(message):
    return set(re.findall(r'(?u)\b\w\w+\b', message['body'].lower()))


def evaluate_reviewed(db, user):
    bundle = bundle_required()
    query = scoped(db, ScenarioLabelReview, user.organization_id).order_by(ScenarioLabelReview.created_at.desc(), ScenarioLabelReview.id).limit(2001)
    reviews = list(db.scalars(query))
    if len(reviews) > 2000:
        raise HTTPException(409, 'Benchmark exceeds 2,000 reviews; partition the organizational content before evaluating.')
    selected, seen, excluded = [], set(), Counter()
    corpus_inputs = {digest(message_input(row)) for row in bundle['corpus.json']['examples']}
    corpus_tokens = [normalized_tokens(row) for row in bundle['corpus.json']['examples']]
    seen_inputs = set()
    for review in reviews:
        scenario = owned(db, Scenario, review.scenario_id, user)
        if scenario.status != 'approved' or not valid_review(review, scenario):
            excluded['unapproved_or_invalid_review'] += 1; continue
        key = (scenario.family_id, review.language)
        if key in seen:
            excluded['repeated_family_language'] += 1; continue
        seen.add(key)
        message = message_input(scenario.variants[review.language]['baseline'])
        tokens = normalized_tokens(message)
        overlap = digest(message) in corpus_inputs or any(len(tokens & other) / max(1, len(tokens | other)) >= .9 for other in corpus_tokens)
        if overlap or digest(message) in seen_inputs:
            excluded['corpus_overlap_or_duplicate'] += 1; continue
        seen_inputs.add(digest(message))
        prediction = predict(message, bundle)
        selected.append({'review_id': review.id, 'scenario_id': scenario.id, 'family_id': scenario.family_id, 'version': scenario.version,
                         'version_digest': review.version_digest, 'language': review.language, 'label': review.label,
                         'input_digest': review.input_digest, 'predicted_label': prediction['predicted_label'], 'rules_label': prediction['rules']['label']})
    languages, sufficient = {}, True
    for language in ('en', 'ur'):
        rows = [row for row in selected if row['language'] == language]
        labels = Counter(r['label'] for r in rows)
        families = len({r['family_id'] for r in rows})
        enough = families >= 20 and all(labels[label] >= 5 for label in ('suspicious', 'legitimate'))
        sufficient = sufficient and enough
        languages[language] = {'sufficient': enough, 'family_count': families, 'class_counts': dict(labels),
                               'model': metrics([r['label'] for r in rows], [r['predicted_label'] for r in rows]) if enough else None,
                               'rules': metrics([r['label'] for r in rows], [r['rules_label'] for r in rows]) if enough else None}
    provenance = {'notice': 'operator-attested-review-v1', 'selection': 'one approved explicitly reviewed baseline per family/language; corpus/near-duplicate overlap excluded',
                  'reviews': selected, 'excluded': dict(excluded)}
    overall = {'model': metrics([r['label'] for r in selected], [r['predicted_label'] for r in selected]),
               'rules': metrics([r['label'] for r in selected], [r['rules_label'] for r in selected])} if sufficient else None
    return persist_evaluation(db, user, 'reviewed', 'operator-attested-review-v1', digest(provenance), provenance,
                              {'examples': len(selected), 'families': len({r['family_id'] for r in selected}), 'excluded': dict(excluded)},
                              {'sufficient': sufficient, 'overall': overall, 'languages': languages},
                              LIMITATIONS + ['Operator attestation is not independent real-world validation. Headline metrics require at least 20 families and five examples per class in each language.'], bundle)
