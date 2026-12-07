"""Explicit offline training on frozen synthetic partitions. No database imports."""
import hashlib
from pathlib import Path
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import LogisticRegression
from detector.inference import (canonical, decode, digest, LIMITATIONS, MODEL_VERSION, DATASET_VERSION,
                                metrics, rules, score, select_threshold, text_input, validate_corpus, validate_model)


def main(output_dir=None):
    if sklearn.__version__ != '1.9.1':
        raise RuntimeError('Training requires pinned scikit-learn 1.9.1.')
    root = Path(output_dir) if output_dir is not None else Path(__file__).resolve().parent / 'artifacts'
    corpus = decode((root / 'corpus.json').read_bytes())
    splits = decode((root / 'splits.json').read_bytes())
    rows = validate_corpus(corpus, splits)
    partitions = {name: [r for r in rows if r['family'] in splits[name]] for name in ('train', 'development', 'test')}
    features = FeatureUnion([('word', TfidfVectorizer(ngram_range=(1, 2))),
                             ('char', TfidfVectorizer(analyzer='char', ngram_range=(3, 5)))])
    train = partitions['train']
    matrix = features.fit_transform([text_input(r) for r in train])
    classifier = LogisticRegression(C=1, solver='liblinear', class_weight='balanced', random_state=42, max_iter=1000)
    classifier.fit(matrix, [int(r['label'] == 'suspicious') for r in train])
    development = partitions['development']
    dev_scores = classifier.predict_proba(features.transform([text_input(r) for r in development]))[:, 1].tolist()
    threshold = select_threshold([r['label'] for r in development], dev_scores)
    model = {'schema': 1, 'version': MODEL_VERSION, 'dataset_version': DATASET_VERSION, 'sklearn_version': sklearn.__version__,
             'features': {'word': [1, 2], 'char': [3, 5], 'lowercase': True, 'norm': 'l2'},
             'classifier': {'C': 1, 'penalty': 'l2', 'solver': 'liblinear', 'class_weight': 'balanced', 'seed': 42, 'max_iter': 1000},
             'threshold': threshold, 'intercept': float(classifier.intercept_[0])}
    offset = 0
    for name, vectorizer in features.transformer_list:
        size = len(vectorizer.vocabulary_)
        model[name] = {'vocabulary': {key: int(value) for key, value in vectorizer.vocabulary_.items()},
                       'idf': vectorizer.idf_.tolist(), 'coefficients': classifier.coef_[0, offset:offset + size].tolist()}
        offset += size
    validate_model(model)
    # Validate pure JSON inference against sklearn on all rows before publishing.
    expected = classifier.predict_proba(features.transform([text_input(r) for r in rows]))[:, 1]
    if max(abs(score(model, r) - expected[i]) for i, r in enumerate(rows)) > 1e-10:
        raise RuntimeError('Exported inference differs from training pipeline.')
    model_raw = canonical(model)
    (root / 'model.json').write_bytes(model_raw)
    model_digest = hashlib.sha256(model_raw).hexdigest()
    test = partitions['test']  # Locked test only read after threshold is frozen.
    def evaluate(selected):
        truth = [r['label'] for r in selected]
        return {'model': metrics(truth, ['suspicious' if score(model, r) >= threshold else 'legitimate' for r in selected]),
                'rules': metrics(truth, [rules(r)['label'] for r in selected]),
                'family_count': len({r['family'] for r in selected}), 'template_group_count': len({r['group'] for r in selected})}
    evaluation = {'schema': 1, 'kind': 'synthetic', 'dataset_version': DATASET_VERSION, 'model_version': MODEL_VERSION,
                  'model_digest': model_digest, 'corpus_digest': hashlib.sha256((root / 'corpus.json').read_bytes()).hexdigest(),
                  'splits_digest': hashlib.sha256((root / 'splits.json').read_bytes()).hexdigest(), 'threshold': threshold,
                  'threshold_selection': 'development macro F1; ties nearest 0.50 then smaller; test not tuned',
                  'family_counts': {k: len(splits[k]) for k in partitions}, 'message_counts': {k: len(v) for k, v in partitions.items()},
                  'overall': evaluate(test), 'languages': {language: evaluate([r for r in test if r['language'] == language]) for language in ('en', 'ur')},
                  'test_provenance': [{k: r[k] for k in ('family', 'group', 'language', 'label')} | {'input_digest': digest({k: r[k] for k in ('subject', 'sender', 'body')})} for r in test],
                  'limitations': LIMITATIONS + ['Only six held-out context/template groups; 24 families include paired case variations. Synthetic results do not establish independent or real-world accuracy.']}
    (root / 'evaluation.json').write_bytes(canonical(evaluation))
    manifest = {'schema': 1, 'files': {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in ('model.json', 'corpus.json', 'splits.json', 'evaluation.json')}}
    (root / 'manifest.json').write_bytes(canonical(manifest))
    print(canonical({'threshold': threshold, 'synthetic_test': evaluation['overall'], 'languages': evaluation['languages']}).decode())


if __name__ == '__main__':
    main()
