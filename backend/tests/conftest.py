"""Integration fixtures confined to an explicitly named PostgreSQL test database."""
import os
from pathlib import Path
import sys
from uuid import uuid4

import pytest
from dotenv import dotenv_values
from sqlalchemy.engine import make_url

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
if not os.getenv('DATABASE_URL'):
    local = dotenv_values(BACKEND.parent / '.local.env')
    password = local.get('POSTGRES_PASSWORD')
    if not password:
        raise RuntimeError('Create .local.env and start the isolated test database first.')
    os.environ['DATABASE_URL'] = f'postgresql+psycopg://phishyou:{password}@127.0.0.1:15432/phishyou_test'
if make_url(os.environ['DATABASE_URL']).database != 'phishyou_test':
    raise RuntimeError('Tests may only use the phishyou_test database; refusing to modify another database.')
os.environ['LOCAL_DEVELOPMENT'] = 'true'
from cryptography.fernet import Fernet
os.environ['AI_ENCRYPTION_KEY'] = Fernet.generate_key().decode()

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import delete
from core.database import Base, SessionLocal, engine
from core.security import hasher
from main import app
from models import Organization, User

PASSWORD = 'Fictional-test-password-42!'


@pytest.fixture(scope='session', autouse=True)
def migrate_database():
    command.upgrade(Config(str(BACKEND / 'alembic.ini')), 'head')
    yield
    engine.dispose()


@pytest.fixture(scope='session')
def password_hash():
    return hasher.hash(PASSWORD)


@pytest.fixture(autouse=True)
def isolate_and_block_external_calls(monkeypatch, migrate_database):
    with engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(delete(table))
    def forbidden(*args, **kwargs):
        raise AssertionError('An unmocked external AI request was attempted.')
    monkeypatch.setattr('services.ai_usage.build_provider', forbidden)


def request(client, method, path, status=200, **kwargs):
    response = client.request(method, '/api/v1' + path, **kwargs)
    assert response.status_code == status, f'{method} {path}: {response.status_code} {response.text}'
    return response.json()


@pytest.fixture
def world(password_hash):
    users = {}
    with SessionLocal.begin() as db:
        for slug in ('test-alpha', 'test-beta'):
            org = Organization(slug=slug, name=slug, demo=True)
            db.add(org); db.flush()
            for role in ('admin', 'trainer', 'auditor', 'participant'):
                user = User(organization_id=org.id, name=f'{slug} {role}', email=f'{role}@example.invalid', role=role,
                            password_hash=password_hash, must_change_password=False)
                db.add(user); db.flush(); users[(slug, role)] = user
    clients = []
    def login(role='admin', slug='test-alpha'):
        client = TestClient(app, base_url='http://localhost:8000', headers={'Origin': 'http://localhost:8000'}, client=(str(uuid4()), 1234))
        data = request(client, 'POST', '/auth/login', json={'organization': slug, 'email': f'{role}@example.invalid', 'password': PASSWORD})
        client.headers['X-CSRF-Token'] = data['csrf_token']
        clients.append(client)
        return client
    yield {'users': users, 'login': login}
    for client in clients:
        client.close()


@pytest.fixture
def campaign(world):
    from datetime import timedelta
    from core.database import now
    from services.seed import example_variants
    admin = world['login']('admin'); trainer = world['login']('trainer'); learner = world['login']('participant')
    policy = request(trainer, 'POST', '/policies', json={'title': 'Verification policy', 'source': 'Fictional handbook', 'section': '1', 'text': 'Always verify unusual requests independently.'})
    request(trainer, 'POST', f"/policies/{policy['id']}/transition", json={'action': 'submit'})
    request(admin, 'POST', f"/policies/{policy['id']}/transition", json={'action': 'approve'})
    scenarios = []
    for index, suspicious in enumerate((True, False)):
        scenario = request(trainer, 'POST', '/scenarios', json={'title': f'Test message {index}', 'objective': 'Request verification', 'suspicious': suspicious,
                           'policy_id': policy['id'], 'variants': example_variants('Request verification', suspicious, index)})
        request(trainer, 'POST', f"/scenarios/{scenario['id']}/transition", json={'action': 'submit'})
        request(admin, 'POST', f"/scenarios/{scenario['id']}/transition", json={'action': 'approve'})
        scenarios.append(scenario)
    payload = {'name': 'Offline training cycle', 'scenario_ids': [s['id'] for s in scenarios],
               'participant_ids': [world['users'][('test-alpha', 'participant')].id], 'authorized': True, 'due_at': (now() + timedelta(days=1)).isoformat()}
    row = request(trainer, 'POST', '/campaigns', json=payload)
    request(trainer, 'POST', f"/campaigns/{row['id']}/transition", json={'action': 'submit'})
    request(admin, 'POST', f"/campaigns/{row['id']}/transition", json={'action': 'approve'})
    request(trainer, 'POST', f"/campaigns/{row['id']}/transition", json={'action': 'start'})
    assignment = request(learner, 'GET', '/learning/assignments')[0]
    return {'admin': admin, 'trainer': trainer, 'learner': learner, 'row': row, 'assignment': assignment, 'scenarios': scenarios, 'payload': payload, 'policy': policy}
