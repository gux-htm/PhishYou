"""Explicit offline release check: two temporary runs, no installed-file writes."""
from pathlib import Path
from tempfile import TemporaryDirectory
from detector import inference, train
from detector.build_corpus import build


def main():
    inference.load_bundle()
    names = ('corpus.json', 'splits.json', 'model.json', 'evaluation.json', 'manifest.json')
    expected = {name: (inference.ARTIFACTS / name).read_bytes() for name in names}
    corpus, splits = build()
    for _ in range(2):
        with TemporaryDirectory(prefix='offline-detector-') as directory:
            root = Path(directory)
            (root / 'corpus.json').write_bytes(inference.canonical(corpus))
            (root / 'splits.json').write_bytes(inference.canonical(splits))
            train.main(root)
            if any((root / name).read_bytes() != expected[name] for name in names):
                raise RuntimeError('Reproduction differs from the packaged frozen bundle. Release blocked; never tune the test split.')
    print('Two offline runs are byte-identical to the frozen packaged bundle; sklearn/standard-library inference parity passed.')


if __name__ == '__main__':
    main()
