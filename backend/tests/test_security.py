from datetime import timedelta
from http.cookies import SimpleCookie
from time import sleep
from uuid import uuid4

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, OperationalError
from conftest import PASSWORD, request
from core.database import SessionLocal, get_db, now
from core.security import COOKIE, digest
from main import app
from models import AuthSession, Department, User
from routers import auth, organizations, policies, scenarios, campaigns, learning, reports, audit, usage, ai


def test_health_empty_reports_and_no_auth():
    with TestClient(app) as client:
        request(client, 'GET', '/health')
        request(client, 'GET', '/reports', 401)
        request(client, 'GET', '/ai/status', 401)
        request(client, 'POST', '/auth/login', 403, json={'organization': 'x', 'email': 'a@b.c', 'password': 'wrong'})


def test_wrong_password_throttle_and_no_fake_success(world):
    with TestClient(app, base_url='http://localhost:8000', headers={'Origin': 'http://localhost:8000'}) as client:
        payload = {'organization': 'test-alpha', 'email': 'admin@example.invalid', 'password': 'not-the-password'}
        for _ in range(10):
            request(client, 'POST', '/auth/login', 401, json=payload)
        request(client, 'POST', '/auth/login', 429, json={**payload, 'password': PASSWORD})
        request(client, 'GET', '/auth/session', 401)


def test_cookie_csrf_origin_and_logout(world):
    client = world['login']()
    data = request(client, 'GET', '/reports')
    assert data['assignments'] == 0 and data['classification']['percent'] is None
    request(client, 'POST', '/auth/logout', 403, headers={'X-CSRF-Token': 'wrong'})
    request(client, 'POST', '/auth/logout', 403, headers={'Origin': 'https://untrusted.invalid'})
    request(client, 'POST', '/auth/logout')
    request(client, 'GET', '/auth/session', 401)
    response = client.post('/api/v1/auth/login', json={'organization': 'test-alpha', 'email': 'admin@example.invalid', 'password': PASSWORD})
    cookie = response.headers['set-cookie'].lower()
    assert 'httponly' in cookie and 'samesite=strict' in cookie
    assert 'password_hash' not in response.text


@pytest.mark.parametrize('expiry', ['idle', 'absolute', 'revoked'])
def test_session_expiration(world, expiry):
    client = world['login']()
    with SessionLocal.begin() as db:
        row = db.scalar(select(AuthSession))
        if expiry == 'revoked': db.delete(row)
        elif expiry == 'idle': row.last_seen = now() - timedelta(minutes=31)
        else: row.expires_at = now() - timedelta(seconds=1)
    request(client, 'GET', '/auth/session', 401)


def test_temporary_password_and_last_admin(world):
    admin = world['login'](); participant = world['users'][('test-alpha', 'participant')]
    with SessionLocal.begin() as db:
        db.get(User, participant.id).must_change_password = True
    learner = world['login']('participant')
    request(learner, 'GET', '/learning/assignments', 403)
    request(learner, 'POST', '/auth/password', json={'current_password': PASSWORD, 'new_password': PASSWORD + '-changed'})
    request(learner, 'GET', '/learning/assignments')
    id = world['users'][('test-alpha', 'admin')].id
    request(admin, 'PUT', f'/organizations/me/users/{id}', 409, json={'role': 'participant', 'active': True})
    request(admin, 'PUT', f'/organizations/me/users/{id}', 409, json={'role': 'admin', 'active': False})


@pytest.mark.parametrize('role', ['admin', 'trainer', 'auditor', 'participant'])
def test_every_role_boundary(world, role):
    client = world['login'](role)
    request(client, 'GET', '/reports', 403 if role == 'participant' else 200)
    request(client, 'GET', '/audit', 403 if role == 'participant' else 200)
    request(client, 'GET', '/usage', 403 if role == 'participant' else 200)
    request(client, 'GET', '/learning/assignments', 200 if role == 'participant' else 403)
    request(client, 'GET', '/ai/status', 200 if role in ('admin', 'trainer') else 403)
    request(client, 'POST', '/organizations/me/departments', 200 if role == 'admin' else 403, json={'name': 'New department'})
    request(client, 'POST', '/policies', 200 if role in ('admin', 'trainer') else 403,
            json={'title': 'Policy', 'source': 'Handbook', 'section': '1', 'text': 'Independently verify every unusual request.'})


def test_cross_tenant_objects_lists_exports_and_relationships(campaign, world):
    beta = world['login']('admin', 'test-beta')
    for path in (f"/campaigns/{campaign['row']['id']}", f"/scenarios/{campaign['scenarios'][0]['id']}",
                 f"/policies/{campaign['policy']['id']}", f"/reports?campaign_id={campaign['row']['id']}",
                 f"/reports/export?campaign_id={campaign['row']['id']}", f"/usage?campaign_id={campaign['row']['id']}",
                 f"/organizations/me/users/{world['users'][('test-alpha', 'participant')].id}/export"):
        request(beta, 'GET', path, 404)
    assert request(beta, 'GET', '/campaigns') == []
    assert all(user['id'] != world['users'][('test-alpha', 'admin')].id for user in request(beta, 'GET', '/organizations/me/users'))
    with SessionLocal.begin() as db:
        department = Department(organization_id=world['users'][('test-beta', 'admin')].organization_id, name='Other tenant')
        db.add(department); db.flush(); department_id = department.id
    with pytest.raises(IntegrityError), SessionLocal.begin() as db:
        db.get(User, world['users'][('test-alpha', 'participant')].id).department_id = department_id


def test_self_approval_forbidden_and_client_scores_rejected(world):
    admin = world['login']()
    policy = request(admin, 'POST', '/policies', json={'title': 'Policy', 'source': 'Book', 'section': '1', 'text': 'Verify independently before classifying.'})
    request(admin, 'POST', f"/policies/{policy['id']}/transition", json={'action': 'submit'})
    request(admin, 'POST', f"/policies/{policy['id']}/transition", 403, json={'action': 'approve'})
    learner = world['login']('participant')
    request(learner, 'POST', f'/learning/sessions/{uuid4()}/actions', 422,
            json={'scenario_id': str(uuid4()), 'request_id': str(uuid4()), 'action': 'report', 'score': 100})


def test_all_database_dependencies_finalize_before_response():
    found = 0
    def visit(dependency):
        nonlocal found
        if dependency.call is get_db:
            found += 1
            assert dependency.scope == 'function'
        for child in dependency.dependencies:
            visit(child)
    for module in (auth, organizations, policies, scenarios, campaigns, learning, reports, audit, usage, ai):
        for route in module.router.routes:
            if isinstance(route, APIRoute):
                visit(route.dependant)
    assert found >= 48


def test_login_session_is_committed_before_response_start(world, monkeypatch):
    original_commit = SessionLocal.class_.commit
    def delayed_commit(db):
        sleep(0.25)
        return original_commit(db)
    monkeypatch.setattr(SessionLocal.class_, 'commit', delayed_commit)
    observed = []
    async def boundary(scope, receive, send):
        async def inspect(message):
            if message['type'] == 'http.response.start' and scope['path'] == '/api/v1/auth/login':
                assert message['status'] == 200
                cookies = SimpleCookie()
                for key, value in message['headers']:
                    if key.lower() == b'set-cookie':
                        cookies.load(value.decode())
                with SessionLocal() as db:
                    visible = db.scalar(select(AuthSession.id).where(AuthSession.token_hash == digest(cookies[COOKIE].value)))
                observed.append(bool(visible))
            await send(message)
        await app(scope, receive, inspect)
    with TestClient(boundary, base_url='http://localhost:8000', headers={'Origin': 'http://localhost:8000'}) as client:
        data = request(client, 'POST', '/auth/login', json={'organization': 'test-alpha', 'email': 'admin@example.invalid', 'password': PASSWORD})
        assert observed == [True]
        client.headers['X-CSRF-Token'] = data['csrf_token']
        request(client, 'GET', '/reports')
        request(client, 'POST', '/auth/logout')
        request(client, 'GET', '/auth/session', 401)


def test_failed_commit_never_issues_a_successful_login_cookie(world, monkeypatch):
    def fail(db):
        raise OperationalError('test', {}, Exception('unavailable'))
    monkeypatch.setattr(SessionLocal.class_, 'commit', fail)
    with TestClient(app, base_url='http://localhost:8000', headers={'Origin': 'http://localhost:8000'}) as client:
        response = client.post('/api/v1/auth/login', json={'organization': 'test-alpha', 'email': 'admin@example.invalid', 'password': PASSWORD})
        assert response.status_code == 503
        assert 'set-cookie' not in response.headers
    with SessionLocal() as db:
        assert db.scalar(select(AuthSession.id)) is None


def test_changed_password_logout_and_relogin(world):
    client = world['login']()
    request(client, 'POST', '/auth/password', json={'current_password': PASSWORD, 'new_password': PASSWORD + '-changed'})
    request(client, 'POST', '/auth/logout')
    request(client, 'POST', '/auth/login', 401, json={'organization': 'test-alpha', 'email': 'admin@example.invalid', 'password': PASSWORD})
    data = request(client, 'POST', '/auth/login', json={'organization': 'test-alpha', 'email': 'admin@example.invalid', 'password': PASSWORD + '-changed'})
    client.headers['X-CSRF-Token'] = data['csrf_token']
    request(client, 'GET', '/auth/session')
    request(client, 'GET', '/reports')


def test_distinct_test_cookie_is_issued_and_deleted(world, monkeypatch):
    monkeypatch.setattr('routers.auth.COOKIE', 'phishyou_test_session')
    monkeypatch.setattr('core.security.COOKIE', 'phishyou_test_session')
    client = world['login']()
    assert 'phishyou_test_session' in client.cookies
    assert COOKIE not in client.cookies
    request(client, 'GET', '/reports')
    request(client, 'POST', '/auth/logout')
    assert 'phishyou_test_session' not in client.cookies


def test_database_outage_is_explicit(monkeypatch):
    def fail(*args, **kwargs):
        raise OperationalError('test', {}, Exception('unavailable'))
    monkeypatch.setattr('main.engine.connect', fail)
    with TestClient(app) as client:
        data = request(client, 'GET', '/health', 503)
        assert 'error' in data and 'unavailable' not in str(data.get('status', ''))
