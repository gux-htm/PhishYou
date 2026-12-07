from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from conftest import request
from core.database import SessionLocal, now
from main import app
from core.security import public
from models import ActionEvent, AIRequest, Assignment, AuditEvent, Campaign, CampaignItem, ConsentRecord, Exercise, Organization, Policy, Scenario, User
from routers.reports import safe_cell
from services.seed import (READY_DEMO_KEY, READY_DEMO_NAME, READY_DEMO_POLICY, READY_DEMO_SCENARIOS,
                           example_variants, provision_organization, provision_ready_demo, ready_demo_marker, seed_organization)


def ready_organization(world):
    org_id = world['users'][('test-alpha', 'trainer')].organization_id
    with SessionLocal.begin() as db:
        db.get(Organization, org_id).slug = 'demo-alpha'
    return org_id


def test_ready_demo_shape_and_preserves_existing_data(world):
    org_id = ready_organization(world)
    with SessionLocal.begin() as db:
        trainer = world['users'][('test-alpha', 'trainer')]
        db.add(Policy(organization_id=org_id, author_id=trainer.id, title='Existing draft policy', source='Book', section='1', text='Keep existing policy unchanged.'))
        db.add(Scenario(organization_id=org_id, author_id=trainer.id, title='Existing draft scenario', objective='Request verification',
                        suspicious=True, variants=example_variants('Request verification', True, 5)))
    with SessionLocal() as db:
        before = {model: {row.id: public(row) for row in db.scalars(select(model))} for model in (Organization, User, Policy, Scenario)}
    with SessionLocal.begin() as db:
        result = provision_ready_demo(db, 'demo-alpha')
        assert result['created']
    with SessionLocal() as db:
        for model, records in before.items():
            assert all(public(db.get(model, id)) == value for id, value in records.items())
        campaign = db.get(Campaign, result['campaign_id'])
        assert campaign.name == READY_DEMO_NAME and campaign.status == 'draft'
        assert campaign.author_id == trainer.id and not campaign.authorized and campaign.approved_by is None
        assert campaign.due_at > now() and campaign.ended_at is None
        items = list(db.scalars(select(CampaignItem).where(CampaignItem.campaign_id == campaign.id).order_by(CampaignItem.position)))
        assert [i.position for i in items] == [0, 1]
        scenarios = [db.get(Scenario, i.scenario_id) for i in items]
        assert {s.suspicious for s in scenarios} == {True, False}
        assert tuple(s.title for s in scenarios) == READY_DEMO_SCENARIOS
        from schemas import Variants
        for scenario in scenarios:
            assert scenario.status == 'approved' and scenario.author_id == trainer.id and scenario.verification_required
            Variants.model_validate(scenario.variants)
            for language in ('en', 'ur'):
                for phase in ('baseline', 'followup'):
                    assert scenario.variants[language][phase]['sender'].endswith('.example.invalid')
        assert scenarios[0].policy_id == scenarios[1].policy_id
        policy = db.get(Policy, scenarios[0].policy_id)
        assert policy.title == READY_DEMO_POLICY and policy.status == 'approved'
        assert 'not a real administrator review' in policy.text
        assignments = list(db.scalars(select(Assignment).where(Assignment.campaign_id == campaign.id)))
        assert len(assignments) == 1 and assignments[0].consent == 'pending' and assignments[0].coached_at is None
        assert assignments[0].user_id == world['users'][('test-alpha', 'participant')].id
        for model in (ActionEvent, ConsentRecord, Exercise, AIRequest):
            assert not list(db.scalars(select(model)))
        events = list(db.scalars(select(AuditEvent)))
        assert len(events) == 1 and events[0].actor_id is None and events[0].subject_id == campaign.id
        assert events[0].details['fixture_key'] == READY_DEMO_KEY
        assert events[0].details['synthetic_preapproval'] and not events[0].details['organizational_authorization']


def test_ready_demo_never_restores_edited_or_erased_data_after_retention(world):
    org_id = ready_organization(world)
    from services.retention import erase_participant, maintain
    with SessionLocal.begin() as db:
        result = provision_ready_demo(db, 'demo-alpha')
        campaign = db.get(Campaign, result['campaign_id'])
        campaign.name, campaign.status, campaign.due_at = 'Edited by user', 'cancelled', now() - timedelta(days=2)
        campaign.ended_at = now() - timedelta(days=2)
        marker = ready_demo_marker(db, org_id)
        marker.created_at = now() - timedelta(days=366)
        for actor_id, details in ((None, {}), (None, {'fixture_key': 'other'}),
                                  (world['users'][('test-alpha', 'admin')].id, {'fixture_key': READY_DEMO_KEY})):
            db.add(AuditEvent(organization_id=org_id, action='demo.fixture_created', actor_id=actor_id,
                              details=details, created_at=marker.created_at))
        actor = db.get(User, world['users'][('test-alpha', 'admin')].id)
        target = db.get(User, world['users'][('test-alpha', 'participant')].id)
        erase_participant(db, actor, target)
        maintain(db, actor)
    with SessionLocal() as db:
        before = {model: {row.id: public(row) for row in db.scalars(select(model))} for model in (User, Policy, Scenario, Campaign, Assignment, AuditEvent)}
        old_events = list(db.scalars(select(AuditEvent).where(AuditEvent.created_at < now() - timedelta(days=365))))
        assert len(old_events) == 1 and old_events[0].actor_id is None
    with SessionLocal.begin() as db:
        repeated = provision_ready_demo(db, 'demo-alpha')
        assert repeated == {'created': False, 'campaign_id': result['campaign_id']}
    with SessionLocal() as db:
        for model, records in before.items():
            assert {row.id: public(row) for row in db.scalars(select(model))} == records
        assert not list(db.scalars(select(Assignment)))


@pytest.mark.parametrize('slug', ['demo-beta', 'test-alpha', 'another-org'])
def test_ready_demo_rejects_other_slugs(world, slug):
    with SessionLocal.begin() as db:
        with pytest.raises(ValueError, match='restricted'):
            provision_ready_demo(db, slug)
        assert not list(db.scalars(select(Campaign)))


def test_ready_demo_rejects_missing_or_nonfictional_org(world):
    with SessionLocal.begin() as db:
        with pytest.raises(ValueError, match='existing demo-alpha'):
            provision_ready_demo(db, 'demo-alpha')
    org_id = ready_organization(world)
    with SessionLocal.begin() as db:
        db.get(Organization, org_id).demo = False
        db.flush()
        with pytest.raises(ValueError, match='marked fictional'):
            provision_ready_demo(db, 'demo-alpha')
        assert not list(db.scalars(select(Campaign)))


@pytest.mark.parametrize('role', ['trainer', 'admin', 'participant'])
def test_ready_demo_rejects_missing_active_role_without_creating_accounts(world, role):
    ready_organization(world)
    with SessionLocal.begin() as db:
        db.get(User, world['users'][('test-alpha', role)].id).active = False
        db.flush()
        with pytest.raises(ValueError, match=f'active {role}'):
            provision_ready_demo(db, 'demo-alpha')
        assert len(list(db.scalars(select(User)))) == 8
        assert not list(db.scalars(select(Policy)))
        assert not list(db.scalars(select(Campaign)))


@pytest.mark.parametrize('model', [Policy, Scenario, Campaign])
def test_ready_demo_rejects_reserved_label_collisions(world, model):
    org_id = ready_organization(world)
    author = world['users'][('test-alpha', 'trainer')].id
    values = {Policy: {'title': READY_DEMO_POLICY, 'source': 'Book', 'section': '1', 'text': 'Existing policy text.'},
              Scenario: {'title': READY_DEMO_SCENARIOS[0], 'objective': 'Request verification', 'suspicious': True,
                         'variants': example_variants('Request verification', True, 4)},
              Campaign: {'name': READY_DEMO_NAME, 'due_at': now() + timedelta(days=1)}}
    with SessionLocal.begin() as db:
        existing = model(organization_id=org_id, author_id=author, **values[model])
        db.add(existing); db.flush()
        snapshot = public(existing)
        with pytest.raises(ValueError, match='Reserved'):
            provision_ready_demo(db, 'demo-alpha')
        assert public(existing) == snapshot
        assert not ready_demo_marker(db, org_id)
        assert not list(db.scalars(select(Assignment)))


def test_concurrent_ready_demo_commands_create_only_one_fixture(world):
    org_id = ready_organization(world)
    barrier = Barrier(2)
    def provision():
        with SessionLocal.begin() as db:
            barrier.wait(timeout=10)
            return provision_ready_demo(db, 'demo-alpha')
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(provision) for _ in range(2)]
        results = [future.result(timeout=20) for future in futures]
    assert sorted(result['created'] for result in results) == [False, True]
    assert results[0]['campaign_id'] == results[1]['campaign_id']
    with SessionLocal() as db:
        assert len(list(db.scalars(select(Campaign).where(Campaign.organization_id == org_id)))) == 1
        assert len(list(db.scalars(select(AuditEvent)))) == 1


def test_demo_metadata_authorization_and_normal_approval_gates(world):
    ready_organization(world)
    with SessionLocal.begin() as db:
        result = provision_ready_demo(db, 'demo-alpha')
        db.get(Campaign, result['campaign_id']).name = 'Renamed fixture'
    id = result['campaign_id']
    path = f'/campaigns/{id}'
    admin = world['login']('admin', 'demo-alpha')
    trainer = world['login']('trainer', 'demo-alpha')
    detail = request(admin, 'GET', path)
    assert detail['demo_fixture'] == {'key': READY_DEMO_KEY, 'synthetic_preapproval': True}
    assert not detail['authorized'] and detail['name'] == 'Renamed fixture'
    request(admin, 'POST', path + '/transition', 409, json={'action': 'submit'})
    request(admin, 'POST', path + '/transition', 409, json={'action': 'start'})
    assert admin.put('/api/v1' + path + '/authorization', json={'authorized': True}, headers={'X-CSRF-Token': 'wrong'}).status_code == 403
    request(admin, 'PUT', path + '/authorization', 422, json={'authorized': 'true'})
    request(admin, 'PUT', path + '/authorization', 422, json={'authorized': True, 'author_id': 'fake'})
    request(world['login']('admin', 'test-beta'), 'GET', path, 404)
    request(world['login']('admin', 'test-beta'), 'PUT', path + '/authorization', 404, json={'authorized': True})
    for role in ('auditor', 'participant'):
        request(world['login'](role, 'demo-alpha'), 'PUT', path + '/authorization', 403, json={'authorized': True})
    attested = request(admin, 'PUT', path + '/authorization', json={'authorized': True})
    assert attested['authorized'] and attested['author_id'] == detail['author_id'] and attested['status'] == 'draft'
    request(admin, 'PUT', path + '/authorization', json={'authorized': True})
    request(trainer, 'PUT', path + '/authorization', json={'authorized': False})
    request(admin, 'PUT', path + '/authorization', json={'authorized': True})
    with SessionLocal() as db:
        events = list(db.scalars(select(AuditEvent).where(AuditEvent.action == 'campaign.authorization_attested')))
        assert len(events) == 2 and all(event.actor_id == world['users'][('test-alpha', 'admin')].id for event in events)
    request(admin, 'POST', path + '/transition', json={'action': 'submit'})
    request(admin, 'PUT', path + '/authorization', 409, json={'authorized': False})
    request(trainer, 'POST', path + '/transition', 403, json={'action': 'approve'})
    approved = request(admin, 'POST', path + '/transition', json={'action': 'approve'})
    assert approved['approved_by'] == world['users'][('test-alpha', 'admin')].id
    assert approved['status'] == 'approved'
    with SessionLocal() as db:
        assert not list(db.scalars(select(Exercise)))
        assignment = db.scalar(select(Assignment))
        assert assignment.consent == 'pending'


def test_non_author_trainer_cannot_attest_authorization(campaign, world):
    request(campaign['admin'], 'POST', f"/campaigns/{campaign['row']['id']}/transition", json={'action': 'cancel'})
    with SessionLocal.begin() as db:
        row = db.get(Campaign, campaign['row']['id'])
        row.status, row.authorized = 'draft', False
        db.get(User, world['users'][('test-alpha', 'auditor')].id).role = 'trainer'
    other = world['login']('auditor')
    request(other, 'PUT', f"/campaigns/{row.id}/authorization", 403, json={'authorized': True})
    assert request(campaign['admin'], 'GET', f'/campaigns/{row.id}')['demo_fixture'] is None


def test_chunked_and_declared_body_limits():
    with TestClient(app) as client:
        response = client.post('/api/v1/auth/login', content=iter([b'x' * 300000, b'y' * 300000]))
        assert response.status_code == 413
        response = client.post('/api/v1/auth/login', content=b'{}', headers={'Content-Length': '600000'})
        assert response.status_code == 413
        response = client.post('/api/v1/auth/login', content=b'{}', headers={'Content-Length': 'invalid'})
        assert response.status_code == 400


def test_exports_and_safe_spreadsheet_cells(world):
    admin = world['login']()
    response = admin.get('/api/v1/reports/export?format=csv')
    assert response.status_code == 200 and 'attachment' in response.headers['content-disposition']
    assert 'Exercise,Phase,Status,Rubric,Score' in response.text
    for text in ('=SUM(A1)', '+1', '-1', '@name', '  =formula', '\t=cmd', '\ttext', '\rtext', '\ntext'):
        assert safe_cell(text).startswith("'")
    assert safe_cell('Ordinary text') == 'Ordinary text'
    request(world['login']('participant'), 'GET', '/reports/export', 403)


def test_blank_provisioning_and_demo_seeding_are_idempotent():
    with SessionLocal.begin() as db:
        org = provision_organization(db, 'blank-org', 'Blank organization', 'Admin', 'admin@example.invalid', emit=lambda _: None)
        again = provision_organization(db, 'blank-org', 'Ignored', 'Ignored', 'other@example.invalid', emit=lambda _: None)
        assert org.id == again.id and not org.demo
        users = list(db.scalars(select(User).where(User.organization_id == org.id)))
        assert len(users) == 1 and users[0].must_change_password
        assert not list(db.scalars(select(Scenario).where(Scenario.organization_id == org.id)))
        demo = seed_organization(db, 'demo-test', 'Fictional demo', emit=lambda _: None)
        repeated = seed_organization(db, 'demo-test', 'Ignored', emit=lambda _: None)
        assert demo.id == repeated.id and demo.demo
        assert len(list(db.scalars(select(Scenario).where(Scenario.organization_id == demo.id)))) == 6


def test_other_trainers_cannot_transition_authored_content_or_campaigns(campaign, world):
    with SessionLocal.begin() as db:
        author = world['users'][('test-alpha', 'trainer')]
        admin_user = world['users'][('test-alpha', 'admin')]
        db.get(User, admin_user.id).role = 'trainer'
        policy = Policy(organization_id=author.organization_id, author_id=author.id, title='Draft', source='Book', section='1', text='Verify independently before deciding.')
        db.add(policy); db.flush(); id = policy.id
    other = world['login']('admin')
    request(other, 'POST', f'/policies/{id}/transition', 403, json={'action': 'submit'})
    request(campaign['trainer'], 'POST', f'/policies/{id}/transition', 409, json={'action': 'revise'})
    request(other, 'POST', f"/campaigns/{campaign['row']['id']}/transition", 403, json={'action': 'cancel'})


def test_erasure_preserves_pseudonymous_audit_reference(campaign, world):
    user = world['users'][('test-alpha', 'participant')]
    request(campaign['learner'], 'POST', f"/learning/assignments/{campaign['assignment']['id']}/consent", json={'decision': 'refused'})
    request(campaign['admin'], 'DELETE', f'/organizations/me/users/{user.id}/data')
    with SessionLocal() as db:
        event = db.scalar(select(AuditEvent).where(AuditEvent.action == 'participant.data_erased'))
        assert event.subject_id.startswith('erased:')
        assert not list(db.scalars(select(AuditEvent).where(AuditEvent.subject_id == user.id)))
        assert not list(db.scalars(select(AuditEvent).where(AuditEvent.actor_id == user.id)))
