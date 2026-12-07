"""Frozen artifacts and consent-gated persistence; fictional test DB only."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import timedelta
import hashlib
import math
import pytest
from sqlalchemy import select
from conftest import request
from core.database import SessionLocal, engine, now
from detector import inference as inf
from models import Campaign, DetectorPrediction, Scenario
from services import detector
from test_training import begin, complete


def test_frozen_corpus_training_only_features_and_honest_metrics():
    from detector.build_corpus import build
    bundle = inf.load_bundle()
    corpus, splits = build()
    assert corpus == bundle['corpus.json'] and splits == bundle['splits.json']
    train = [r for r in corpus['examples'] if r['family'] in splits['train']]
    for component in ('word', 'char'):
        documents = [set(inf.features(inf.text_input(r), component)) for r in train]
        part = bundle['model.json'][component]
        assert set(part['vocabulary']) == set().union(*documents)
        for token, index in part['vocabulary'].items():
            expected = math.log((1 + len(train)) / (1 + sum(token in d for d in documents))) + 1
            assert part['idf'][index] == pytest.approx(expected, abs=1e-12)
    evaluation = bundle['evaluation.json']
    assert evaluation['threshold'] == .5
    assert evaluation['overall']['model'] == evaluation['overall']['rules']
    assert evaluation['overall']['model']['confusion_matrix'] == {'true_positive': 24, 'true_negative': 20, 'false_positive': 4, 'false_negative': 0}
    assert evaluation['overall']['template_group_count'] == 6
    message = corpus['examples'][0]
    assert inf.predict(message) == inf.predict({**message, 'label': 'wrong', 'learner': 'irrelevant'})


@pytest.mark.parametrize('raw', [b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":Infinity}', b'\xff', b'{'])
def test_rejects_invalid_json(raw):
    with pytest.raises(inf.ArtifactError):
        inf.decode(raw)


@pytest.mark.parametrize('field,value', [('threshold', True), ('threshold', .501), ('intercept', float('inf')), ('intercept', 1000001), ('schema', 2)])
def test_model_validation(field, value):
    model = deepcopy(inf.load_bundle()['model.json']); model[field] = value
    with pytest.raises(inf.ArtifactError):
        inf.validate_model(model)


def test_dimensions_splits_and_threshold_selection():
    bundle = inf.load_bundle()
    model = deepcopy(bundle['model.json']); model['word']['coefficients'].pop()
    with pytest.raises(inf.ArtifactError):
        inf.validate_model(model)
    splits = deepcopy(bundle['splits.json']); splits['test'][0] = splits['train'][0]
    with pytest.raises(inf.ArtifactError):
        inf.validate_corpus(bundle['corpus.json'], splits)
    assert inf.select_threshold(['suspicious', 'legitimate'], [.9, .1]) == .5
    with pytest.raises(ValueError):
        inf.metrics(['suspicious'], [])
    with pytest.raises(ValueError):
        inf.select_threshold([], [])


@pytest.mark.parametrize('tamper', ['missing', 'digest', 'evaluation', 'development'])
def test_bundle_corruption_and_false_provenance(monkeypatch, tamper):
    original = inf.load_bundle()
    files = {name: inf.canonical(original[name]) for name in ('corpus.json', 'splits.json', 'model.json', 'evaluation.json')}
    if tamper in ('evaluation', 'development'):
        evaluation = deepcopy(original['evaluation.json'])
        if tamper == 'evaluation':
            evaluation['overall']['model']['accuracy'] = 1
        else:
            evaluation['threshold_selection'] = 'test optimized'
        files['evaluation.json'] = inf.canonical(evaluation)
    files['manifest.json'] = inf.canonical({'schema': 1, 'files': {k: hashlib.sha256(v).hexdigest() for k, v in files.items()}})
    if tamper == 'digest':
        files['model.json'] += b' '
    def read(name):
        if tamper == 'missing':
            raise FileNotFoundError()
        return files[name]
    inf.load_bundle.cache_clear(); monkeypatch.setattr(inf, 'read_artifact', read)
    try:
        with pytest.raises(inf.ArtifactError):
            inf.load_bundle()
    finally:
        inf.load_bundle.cache_clear()


@pytest.mark.parametrize('language', ['en', 'ur'])
def test_gates_idempotence_score_preservation_and_reports(campaign, world, language):
    exercise = begin(campaign, language); learner = campaign['learner']
    path = f"/learning/sessions/{exercise['id']}/detector"
    request(learner, 'POST', path, 409, json={})
    completed = complete(campaign, exercise)
    first = request(learner, 'POST', path, json={})
    assert len(first['predictions']) == 2 and first['educational_score_unchanged'] == 100
    with SessionLocal() as db:
        assert len(list(db.scalars(select(DetectorPrediction)))) == 2
    assert request(learner, 'POST', path, json={}) == first
    engine.dispose()
    assert request(learner, 'GET', path) == first
    assert request(learner, 'GET', f"/learning/sessions/{exercise['id']}")['result'] == completed['result']
    request(learner, 'POST', path, 422, json={'body': 'arbitrary upload'})
    csrf = learner.headers.pop('X-CSRF-Token')
    request(learner, 'POST', path, 403, json={}); learner.headers['X-CSRF-Token'] = csrf
    request(campaign['trainer'], 'POST', path, 403, json={})
    request(world['login']('participant', 'test-beta'), 'POST', path, 404, json={})
    report = request(campaign['admin'], 'GET', '/reports')
    assert report['detector']['analyzed_messages'] == 2 and report['classification']['denominator'] == 2
    assert request(campaign['admin'], 'GET', '/usage')['request_count'] == 0
    export = request(campaign['admin'], 'GET', '/reports/export?format=json')
    assert export['detector']['predictions'] == report['detector']['predictions']
    csv = campaign['admin'].get('/api/v1/reports/export?format=csv')
    assert csv.status_code == 200 and 'Uncalibrated model score' in csv.text
    page = request(campaign['admin'], 'GET', f"/campaigns/{campaign['row']['id']}/detector-results?offset=1&limit=1")
    assert page['total'] == 2 and len(page['predictions']) == 1
    request(campaign['admin'], 'GET', f"/campaigns/{campaign['row']['id']}/detector-results?limit=201", 422)
    request(world['login']('admin', 'test-beta'), 'GET', f"/campaigns/{campaign['row']['id']}/detector-results", 404)
    request(learner, 'GET', '/detector/evaluations', 403)
    request(world['login']('auditor'), 'POST', '/detector/evaluations', 403, json={})


def test_concurrent_analysis_and_consent_withdrawal(campaign):
    exercise = complete(campaign, begin(campaign))
    path = f"/learning/sessions/{exercise['id']}/detector"
    with ThreadPoolExecutor(max_workers=2) as pool:
        pending = [pool.submit(campaign['learner'].post, '/api/v1' + path, json={}) for _ in range(2)]
        data = [r.result(timeout=20) for r in pending]
    assert all(r.status_code == 200 for r in data)
    assert data[0].json()['predictions'] == data[1].json()['predictions']
    with SessionLocal.begin() as db:
        db.scalar(select(DetectorPrediction)).input_digest = '0' * 64
    request(campaign['learner'], 'POST', path, 409, json={})
    request(campaign['learner'], 'POST', f"/learning/assignments/{campaign['assignment']['id']}/consent", json={'decision': 'withdrawn'})
    request(campaign['learner'], 'GET', path, 409)
    request(campaign['learner'], 'POST', path, 409, json={})
    assert request(campaign['admin'], 'GET', '/reports')['detector']['total'] == 0
    assert request(campaign['admin'], 'POST', f"/campaigns/{campaign['row']['id']}/detector-analysis", json={'limit': 20})['created_predictions'] == 0


def test_unavailable_detector_preserves_core(campaign, monkeypatch):
    exercise = complete(campaign, begin(campaign))
    def unavailable():
        raise inf.ArtifactError('private-internal-path')
    monkeypatch.setattr(detector, 'load_bundle', unavailable)
    assert not request(campaign['learner'], 'GET', '/detector/status')['available']
    data = request(campaign['learner'], 'POST', f"/learning/sessions/{exercise['id']}/detector", 503, json={})
    assert 'private-internal-path' not in str(data)
    assert request(campaign['learner'], 'GET', f"/learning/sessions/{exercise['id']}")['result']['score'] == 100
    assert request(campaign['admin'], 'GET', '/reports')['completed_exercises'] == 1


def test_independent_review_init_and_insufficient_evidence(campaign, world):
    scenario = campaign['scenarios'][0]; path = f"/scenarios/{scenario['id']}/detector-review"
    payload = {'language': 'en', 'label': 'suspicious', 'confirmed': True}
    request(campaign['trainer'], 'POST', path, 403, json=payload)
    request(world['login']('admin', 'test-beta'), 'POST', path, 404, json=payload)
    request(campaign['admin'], 'POST', path, 409, json={**payload, 'confirmed': False})
    request(campaign['admin'], 'POST', path, 409, json={**payload, 'label': 'legitimate'})
    review = request(campaign['admin'], 'POST', path, json=payload)
    assert request(campaign['admin'], 'POST', path, json=payload)['id'] == review['id']
    with SessionLocal.begin() as db:
        admin = world['users'][('test-alpha', 'admin')]
        assert detector.initialize(db, admin)['id'] == detector.initialize(db, admin)['id']
    exercise = complete(campaign, begin(campaign))
    predictions = request(campaign['learner'], 'POST', f"/learning/sessions/{exercise['id']}/detector", json={})['predictions']
    reviewed = next(p for p in predictions if p['scenario_id'] == scenario['id'])
    assert reviewed['ground_truth']['provenance'] == 'operator-attested' and reviewed['ground_truth']['review_id'] == review['id']
    evaluation = request(campaign['admin'], 'POST', '/detector/evaluations', json={})
    assert evaluation['kind'] == 'reviewed' and not evaluation['metrics']['sufficient'] and evaluation['metrics']['overall'] is None
    assert request(campaign['admin'], 'POST', '/detector/evaluations', json={})['id'] == evaluation['id']
    assert len(request(campaign['admin'], 'GET', '/detector/evaluations')) == 2
    assert request(world['login']('admin', 'test-beta'), 'GET', '/detector/evaluations') == []
    with SessionLocal.begin() as db:
        db.get(Scenario, scenario['id']).author_id = admin.id
    request(campaign['admin'], 'POST', path, 403, json=payload)


@pytest.mark.parametrize('control', ['erase', 'retention'])
def test_prediction_data_controls(campaign, world, control):
    exercise = complete(campaign, begin(campaign))
    request(campaign['learner'], 'POST', f"/learning/sessions/{exercise['id']}/detector", json={})
    participant = world['users'][('test-alpha', 'participant')]
    assert len(request(campaign['learner'], 'GET', f'/organizations/me/users/{participant.id}/export')['detector_predictions']) == 2
    request(campaign['trainer'], 'POST', f"/campaigns/{campaign['row']['id']}/transition", json={'action': 'complete'})
    if control == 'erase':
        request(campaign['admin'], 'DELETE', f'/organizations/me/users/{participant.id}/data')
    else:
        with SessionLocal.begin() as db:
            db.get(Campaign, campaign['row']['id']).ended_at = now() - timedelta(days=181)
        assert request(campaign['admin'], 'POST', '/organizations/me/maintenance')['assignments_removed'] == 1
    with SessionLocal() as db:
        assert list(db.scalars(select(DetectorPrediction))) == []
