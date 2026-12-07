"""Bounded, transparent TF-IDF inference from trusted, digest-checked JSON only."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import re

ARTIFACTS = Path(__file__).resolve().parent / 'artifacts'
MODEL_VERSION = 'offline-tfidf-lr-v1'
DATASET_VERSION = 'fictional-bilingual-v1'
RULES_VERSION = 'lexical-bypass-v1'
LIMITATIONS = [
    'Project-generated fictional corpus; synthetic labels, not human-reviewed or real-world data.',
    'English and draft Roman Urdu only; spelling, context, negation and adversarial wording can cause errors.',
    'Logistic output is an uncalibrated model score, not reliable confidence or proof of phishing.',
    'No real inbox scanning, external providers, automatic retraining or employee-risk judgments.',
    'Repeated learner exposures are not independent model-validation samples; model accuracy is not learning improvement.',
]


class ArtifactError(ValueError):
    pass


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf8')


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def message_input(message):
    if not isinstance(message, dict) or any(key not in message for key in ('subject', 'sender', 'body')):
        raise ArtifactError('Missing bounded message input.')
    result = {key: message[key] for key in ('subject', 'sender', 'body')}
    for key, maximum in (('subject', 160), ('sender', 160), ('body', 3000)):
        if not isinstance(result[key], str) or not 1 <= len(result[key]) <= maximum:
            raise ArtifactError('Invalid bounded message input.')
    return result


def text_input(message):
    data = message_input(message)
    return '\n'.join(data[key] for key in ('subject', 'sender', 'body'))


# Matches are explanatory lexical signals, not contextual judgments. Negation is
# deliberately not inferred: legitimate reminders can produce false positives.
SIGNALS = (
    ('authentication-secret-request', r'(?:send|share|disclose|provide|reply with|tell me|forward|give me).{0,45}(?:password|mfa code|otp|one.time code|recovery code)'),
    ('verification-bypass', r'(?:skip|avoid|bypass|do not|don.t|without).{0,30}(?:verif|trusted directory|call back|approval|confirm)'),
    ('roman-urdu-secret-request', r'(?:password|otp|mfa code|recovery code).{0,35}(?:bhej|bata|share|de dein)'),
    ('roman-urdu-verification-bypass', r'(?:tasdeeq|directory|manzoori).{0,25}(?:mat|na karein|zaroorat nahin)|bina.{0,15}(?:tasdeeq|manzoori)'),
)


def rules(message):
    text = text_input(message).lower()
    matches = [name for name, pattern in SIGNALS if re.search(pattern, text, re.DOTALL)]
    return {'version': RULES_VERSION, 'label': 'suspicious' if matches else 'legitimate', 'signals': matches}


def metrics(truth, predictions):
    if len(truth) != len(predictions) or any(label not in ('suspicious', 'legitimate') for label in [*truth, *predictions]):
        raise ValueError('Invalid or mismatched observations.')
    tp = sum(t == 'suspicious' and p == 'suspicious' for t, p in zip(truth, predictions))
    fp = sum(t == 'legitimate' and p == 'suspicious' for t, p in zip(truth, predictions))
    fn = sum(t == 'suspicious' and p == 'legitimate' for t, p in zip(truth, predictions))
    tn = sum(t == 'legitimate' and p == 'legitimate' for t, p in zip(truth, predictions))
    def ratio(a, b):
        return a / b if b else 0.0
    classes = {}
    for label, correct, false, missed in (('suspicious', tp, fp, fn), ('legitimate', tn, fn, fp)):
        precision, recall = ratio(correct, correct + false), ratio(correct, correct + missed)
        classes[label] = {'precision': precision, 'recall': recall, 'f1': ratio(2 * precision * recall, precision + recall), 'count': correct + missed}
    return {'count': len(truth), 'confusion_matrix': {'true_positive': tp, 'false_positive': fp, 'false_negative': fn, 'true_negative': tn},
            'accuracy': ratio(tp + tn, len(truth)), 'balanced_accuracy': sum(c['recall'] for c in classes.values()) / 2,
            'macro_f1': sum(c['f1'] for c in classes.values()) / 2, 'per_class': classes}


def select_threshold(truth, scores):
    if not truth or len(truth) != len(scores) or any(not finite(s) or not 0 <= s <= 1 for s in scores):
        raise ValueError('Invalid threshold observations.')
    candidates = [round(i / 100, 2) for i in range(30, 71, 5)]
    scored = [(metrics(truth, ['suspicious' if s >= t else 'legitimate' for s in scores])['macro_f1'], t) for t in candidates]
    return max(scored, key=lambda item: (item[0], -round(abs(item[1] - .5), 4), -item[1]))[1]


def pairs_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ArtifactError('Duplicate JSON key.')
        result[key] = value
    return result


def decode(raw):
    if len(raw) > 16_000_000:
        raise ArtifactError('Artifact exceeds size limit.')
    try:
        return json.loads(raw, object_pairs_hook=pairs_object, parse_constant=lambda _: (_ for _ in ()).throw(ArtifactError('Nonfinite JSON.')))
    except (ValueError, TypeError, UnicodeError, RecursionError) as exc:
        raise ArtifactError('Invalid packaged JSON.') from exc


def finite(value):
    return type(value) in (int, float) and math.isfinite(value) and abs(value) <= 1_000_000


def validate_model(model):
    expected = {'schema', 'version', 'dataset_version', 'sklearn_version', 'features', 'classifier', 'threshold', 'intercept', 'word', 'char'}
    if not isinstance(model, dict) or set(model) != expected:
        raise ArtifactError('Unexpected model schema.')
    if model['schema'] != 1 or model['version'] != MODEL_VERSION or model['dataset_version'] != DATASET_VERSION or model['sklearn_version'] != '1.9.1':
        raise ArtifactError('Unsupported model version.')
    if model['features'] != {'word': [1, 2], 'char': [3, 5], 'lowercase': True, 'norm': 'l2'}:
        raise ArtifactError('Unsupported feature specification.')
    if model['classifier'] != {'C': 1, 'penalty': 'l2', 'solver': 'liblinear', 'class_weight': 'balanced', 'seed': 42, 'max_iter': 1000}:
        raise ArtifactError('Unsupported classifier specification.')
    if not finite(model['threshold']) or model['threshold'] not in [i / 100 for i in range(30, 71, 5)] or not finite(model['intercept']):
        raise ArtifactError('Invalid model threshold/intercept.')
    for name in ('word', 'char'):
        part = model[name]
        if not isinstance(part, dict) or set(part) != {'vocabulary', 'idf', 'coefficients'}:
            raise ArtifactError('Invalid feature component.')
        vocab, idf, coefficients = part['vocabulary'], part['idf'], part['coefficients']
        if not isinstance(vocab, dict) or not 1 <= len(vocab) <= 100000:
            raise ArtifactError('Invalid vocabulary size.')
        if any(not isinstance(k, str) or not 1 <= len(k) <= 200 or type(v) is not int for k, v in vocab.items()) or set(vocab.values()) != set(range(len(vocab))):
            raise ArtifactError('Invalid vocabulary indices.')
        if not isinstance(idf, list) or not isinstance(coefficients, list) or len(idf) != len(vocab) or len(coefficients) != len(vocab):
            raise ArtifactError('Invalid coefficient dimensions.')
        if any(not finite(v) or v < 1 for v in idf) or any(not finite(v) for v in coefficients):
            raise ArtifactError('Invalid numeric feature values.')
    return model


def features(text, component):
    text = text.lower()
    if component == 'word':
        tokens = re.findall(r'(?u)\b\w\w+\b', text)
        return Counter(tokens + [' '.join(tokens[i:i+2]) for i in range(len(tokens) - 1)])
    text = re.sub(r'\s\s+', ' ', text)
    return Counter(text[i:i+n] for n in range(3, 6) for i in range(max(0, len(text) - n + 1)))


def score(model, message):
    text = text_input(message)
    logit = model['intercept']
    for component in ('word', 'char'):
        part = model[component]
        vector = [(part['vocabulary'][key], count * part['idf'][part['vocabulary'][key]])
                  for key, count in features(text, component).items() if key in part['vocabulary']]
        norm = math.sqrt(sum(value * value for _, value in vector))
        if norm:
            logit += sum(value / norm * part['coefficients'][index] for index, value in vector)
    return 1 / (1 + math.exp(-max(-700, min(700, logit))))


def validate_corpus(corpus, splits):
    if not isinstance(corpus, dict) or set(corpus) != {'version', 'provenance', 'construction', 'examples'}:
        raise ArtifactError('Unexpected corpus schema.')
    if not isinstance(splits, dict) or set(splits) != {'schema', 'seed', 'grouping', 'train', 'development', 'test'} or type(splits['schema']) is not int or splits['schema'] != 1:
        raise ArtifactError('Unexpected split schema.')
    if corpus.get('version') != DATASET_VERSION or corpus.get('provenance') != 'project-generated synthetic; not human-reviewed' or splits.get('seed') != 42:
        raise ArtifactError('Invalid corpus provenance or seed.')
    rows = corpus.get('examples', [])
    if not isinstance(rows, list) or len(rows) != 240:
        raise ArtifactError('Expected 120 bilingual fictional families.')
    families, groups, inputs = {}, {}, set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'family', 'group', 'language', 'label', 'subject', 'sender', 'body'} or any(not isinstance(row[k], str) or not 1 <= len(row[k]) <= 80 for k in ('family', 'group')):
            raise ArtifactError('Invalid corpus row schema.')
        if row.get('label') not in ('suspicious', 'legitimate') or row.get('language') not in ('en', 'ur'):
            raise ArtifactError('Invalid corpus label/language.')
        key = digest(message_input(row))
        if key in inputs:
            raise ArtifactError('Duplicate corpus input.')
        inputs.add(key)
        families.setdefault(row['family'], []).append(row)
        groups.setdefault(row['group'], set()).add(row['family'])
    if len(families) != 120 or any(len(r) != 2 or {x['language'] for x in r} != {'en', 'ur'} or len({x['label'] for x in r}) != 1 or len({x['group'] for x in r}) != 1 for r in families.values()):
        raise ArtifactError('Family translation grouping is invalid.')
    if len(groups) != 30 or any(len(group) != 4 for group in groups.values()):
        raise ArtifactError('Expected 30 indivisible template groups.')
    assigned = {}
    for partition, count in (('train', 72), ('development', 24), ('test', 24)):
        ids = splits.get(partition, [])
        if not isinstance(ids, list) or any(not isinstance(i, str) for i in ids) or len(ids) != count or len(set(ids)) != count:
            raise ArtifactError('Invalid frozen partition size.')
        for family in ids:
            if family not in families or family in assigned:
                raise ArtifactError('Unknown or overlapping split family.')
            assigned[family] = partition
        labels = Counter(families[f][0]['label'] for f in ids)
        if labels != {'suspicious': count // 2, 'legitimate': count // 2}:
            raise ArtifactError('Unbalanced family split.')
    if any(len({assigned[f] for f in group}) != 1 for group in groups.values()):
        raise ArtifactError('Near-duplicate context/template group crosses partitions.')
    return rows


def evaluate_rows(model, rows):
    truth = [r['label'] for r in rows]
    return {'model': metrics(truth, ['suspicious' if score(model, r) >= model['threshold'] else 'legitimate' for r in rows]),
            'rules': metrics(truth, [rules(r)['label'] for r in rows]),
            'family_count': len({r['family'] for r in rows}), 'template_group_count': len({r['group'] for r in rows})}


def validate_evaluation(bundle, manifest):
    evaluation, model, corpus, splits = (bundle[name] for name in ('evaluation.json', 'model.json', 'corpus.json', 'splits.json'))
    fields = {'schema', 'kind', 'dataset_version', 'model_version', 'model_digest', 'corpus_digest', 'splits_digest', 'threshold',
              'threshold_selection', 'family_counts', 'message_counts', 'overall', 'languages', 'test_provenance', 'limitations'}
    if not isinstance(evaluation, dict) or set(evaluation) != fields or type(evaluation['schema']) is not int or evaluation['schema'] != 1 or evaluation['kind'] != 'synthetic':
        raise ArtifactError('Unexpected evaluation schema.')
    for key, value in {'model_digest': manifest['files']['model.json'], 'corpus_digest': manifest['files']['corpus.json'],
                       'splits_digest': manifest['files']['splits.json'], 'dataset_version': DATASET_VERSION, 'model_version': model['version'],
                       'threshold': model['threshold'], 'threshold_selection': 'development macro F1; ties nearest 0.50 then smaller; test not tuned'}.items():
        if evaluation[key] != value:
            raise ArtifactError('Evaluation provenance mismatch.')
    partitions = {name: [r for r in corpus['examples'] if r['family'] in splits[name]] for name in ('train', 'development', 'test')}
    development = partitions['development']
    if model['threshold'] != select_threshold([r['label'] for r in development], [score(model, r) for r in development]):
        raise ArtifactError('Threshold does not match frozen development selection.')
    expected = {'family_counts': {k: len(splits[k]) for k in partitions}, 'message_counts': {k: len(v) for k, v in partitions.items()},
                'overall': evaluate_rows(model, partitions['test']),
                'languages': {language: evaluate_rows(model, [r for r in partitions['test'] if r['language'] == language]) for language in ('en', 'ur')},
                'test_provenance': [{k: r[k] for k in ('family', 'group', 'language', 'label')} | {'input_digest': digest(message_input(r))} for r in partitions['test']]}
    if any(canonical(evaluation[k]) != canonical(value) for k, value in expected.items()):
        raise ArtifactError('Evaluation observations or metrics mismatch.')
    if not isinstance(evaluation['limitations'], list) or any(not isinstance(v, str) or len(v) > 1000 for v in evaluation['limitations']) or not set(LIMITATIONS).issubset(evaluation['limitations']):
        raise ArtifactError('Missing evaluation limitations.')


def read_artifact(name):
    path = ARTIFACTS / name
    if path.stat().st_size > 16_000_000:
        raise ArtifactError('Artifact exceeds size limit.')
    return path.read_bytes()


@lru_cache(maxsize=1)
def load_bundle():
    try:
        manifest = decode(read_artifact('manifest.json'))
        names = {'model.json', 'corpus.json', 'splits.json', 'evaluation.json'}
        if not isinstance(manifest, dict) or set(manifest) != {'schema', 'files'} or type(manifest['schema']) is not int or manifest['schema'] != 1 or not isinstance(manifest['files'], dict) or set(manifest['files']) != names or any(not isinstance(v, str) or not re.fullmatch('[a-f0-9]{64}', v) for v in manifest['files'].values()):
            raise ArtifactError('Invalid digest manifest.')
        bundle = {}
        for name in sorted(names):
            raw = read_artifact(name)
            if hashlib.sha256(raw).hexdigest() != manifest['files'][name]:
                raise ArtifactError('Artifact digest mismatch.')
            bundle[name] = decode(raw)
        validate_model(bundle['model.json'])
        validate_corpus(bundle['corpus.json'], bundle['splits.json'])
        validate_evaluation(bundle, manifest)
        bundle['manifest'] = manifest
        return bundle
    except (OSError, KeyError, TypeError, ValueError, AttributeError, RecursionError, OverflowError) as exc:
        raise ArtifactError('Offline detector artifacts are missing or invalid.') from exc


def predict(message, bundle=None):
    bundle = bundle or load_bundle()
    model = bundle['model.json']
    value = score(model, message)
    return {'model_version': model['version'], 'model_digest': bundle['manifest']['files']['model.json'],
            'threshold': model['threshold'], 'model_score': value, 'predicted_label': 'suspicious' if value >= model['threshold'] else 'legitimate',
            'input_digest': digest(message_input(message)), 'rules': rules(message)}
