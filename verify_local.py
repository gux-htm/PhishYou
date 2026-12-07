"""Explicit sequential local/CI release gates; only phishyou_test is provisioned.

Uses Docker and Python, never launches a primary campaign, modifies primary data,
restores primary data or publishes anything. Private backups are not CI artifacts.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
COMPOSE = ['docker', 'compose', '--env-file', str(ROOT / '.local.env')]


def run(args, capture=False):
    result = subprocess.run(args, cwd=ROOT, check=True, text=True, stdout=subprocess.PIPE if capture else None)
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-cache', action='store_true', help='Require a clean image build.')
    parser.add_argument('--skip-browser', action='store_true', help='Partial verification only; never a release pass.')
    args = parser.parse_args()
    run([sys.executable, str(ROOT / 'backend' / 'local_setup.py')])
    build = COMPOSE + ['--profile', 'test', '--profile', 'detector-training', 'build']
    if args.no_cache: build.append('--no-cache')
    run(build + ['test', 'test-app', 'e2e', 'detector-training'])
    run(COMPOSE + ['--profile', 'test', 'up', '-d', '--wait', 'test-db'])
    # Never run reset-based backend tests concurrently with browser acceptance.
    run(COMPOSE + ['--profile', 'test', 'stop', 'test-app'])
    run(COMPOSE + ['--profile', 'test', 'run', '--rm', '--no-deps', 'test'])
    frontend = ['docker', 'run', '--rm', '--mount', f'type=bind,source={ROOT / "frontend"},target=/app', '-w', '/app', 'node:24-alpine']
    run(frontend + ['npm', 'ci'])
    run(frontend + ['npm', 'run', 'typecheck'])
    run(frontend + ['npm', 'test', '--', '--maxWorkers=1', '--no-file-parallelism'])
    run(frontend + ['npm', 'run', 'build'])
    run(frontend + ['npm', 'audit', '--audit-level=high'])
    run(['docker', 'run', '--rm', '--mount', f'type=bind,source={ROOT / "backend"},target=/requirements,readonly', 'python:3.12-slim',
         'sh', '-ec', 'pip install --quiet pip-audit==2.10.1; pip-audit -r /requirements/requirements-test.lock -r /requirements/requirements-training.lock --disable-pip --no-deps'])
    run(COMPOSE + ['--profile', 'detector-training', 'run', '--rm', '--no-deps', 'detector-training', 'python', '-m', 'detector.reproduce'])
    run(COMPOSE + ['--profile', 'test', 'run', '--rm', '--no-deps', 'test-app', 'python', 'manage.py', 'detector-validate'])
    if not args.skip_browser:
        run(COMPOSE + ['--profile', 'test', 'run', '--rm', '--no-deps', 'test-app', 'python', 'tests/e2e_setup.py'])
        run(COMPOSE + ['--profile', 'test', 'up', '-d', '--wait', 'test-app'])
        run(COMPOSE + ['--profile', 'test', 'run', '--rm', 'e2e', 'npm', 'run', 'test:e2e', '--', '--grep-invert', 'restart verification preserves'])
        run(COMPOSE + ['--profile', 'test', 'restart', 'test-app'])
        run(COMPOSE + ['--profile', 'test', 'run', '--rm', '-e', 'E2E_AFTER_RESTART=1', 'e2e', 'npm', 'run', 'test:e2e', '--', '--grep', 'restart verification preserves'])
    # This uses the host helper with PostgreSQL clients only inside Docker.
    backup = json.loads(run([sys.executable, str(ROOT / 'backend' / 'manage.py'), 'backup', '--test-database'], capture=True))
    run([sys.executable, str(ROOT / 'backend' / 'manage.py'), 'verify-backup', '--backup-file', backup['backup']])
    run([sys.executable, str(ROOT / 'backend' / 'manage.py'), 'status', '--test-database'])
    print('Partial gates passed; browser acceptance skipped.' if args.skip_browser else 'All local release gates passed against fictional test data. Primary deployment remains explicit.')


if __name__ == '__main__':
    try:
        main()
    except subprocess.CalledProcessError:
        print('Verification failed; release blocked. No primary deployment was attempted.', file=sys.stderr)
        sys.exit(1)
