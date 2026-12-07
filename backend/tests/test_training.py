from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from uuid import uuid4

import pytest
from sqlalchemy import select
from conftest import request
from core.database import SessionLocal, engine, now
from models import ActionEvent, Assignment, AuditEvent, Campaign, Exercise


def begin(campaign, language='en'):
    learner = campaign['learner']; id = campaign['assignment']['id']
    request(learner, 'POST', f'/learning/assignments/{id}/consent', json={'decision': 'granted'})
    return request(learner, 'POST', f'/learning/assignments/{id}/start', json={'language': language})


def action(campaign, exercise, scenario, name, request_id=None, status=200):
    return request(campaign['learner'], 'POST', f"/learning/sessions/{exercise['id']}/actions", status,
                   json={'scenario_id': scenario['id'], 'action': name, 'request_id': request_id or str(uuid4())})


def complete(campaign, exercise, verify=True, false_positive=False):
    for scenario in campaign['scenarios']:
        if verify:
            action(campaign, exercise, scenario, 'verify')
        exercise = action(campaign, exercise, scenario, 'report' if scenario['suspicious'] or false_positive else 'legitimate')
    return exercise


@pytest.mark.parametrize('language', ['en', 'ur'])
def test_offline_learning_cycle_persistence_and_reports(campaign, language):
    learner = campaign['learner']; assignment = campaign['assignment']['id']
    request(learner, 'POST', f'/learning/assignments/{assignment}/start', 409, json={})
    baseline = begin(campaign, language)
    assert 'result' not in baseline
    for message in baseline['messages']:
        assert message['sender'] is None and message['verification'] is None and message['replies'] == []
        assert not {'suspicious', 'lesson', 'debrief', 'points'} & message.keys()
    engine.dispose()
    resumed = request(learner, 'POST', f'/learning/assignments/{assignment}/start', json={})
    assert resumed['id'] == baseline['id'] and resumed['deadline'] == baseline['deadline']
    request(learner, 'POST', f'/learning/assignments/{assignment}/start', 409, json={'phase': 'followup'})
    baseline = complete(campaign, baseline, verify=False)
    assert baseline['result']['score'] == 50
    request(learner, 'POST', f'/learning/assignments/{assignment}/start', 409, json={'phase': 'followup'})
    request(learner, 'POST', f"/learning/sessions/{baseline['id']}/coaching")
    followup = request(learner, 'POST', f'/learning/assignments/{assignment}/start', json={'phase': 'followup', 'language': language})
    followup = complete(campaign, followup)
    assert followup['result']['score'] == 100
    assert all(i['policy']['version'] == 1 for i in followup['result']['items'])
    report = request(campaign['admin'], 'GET', '/reports')
    assert report['paired_count'] == 1 and report['mean_change'] == 50
    assert report['classification']['numerator'] == 4 and report['classification']['denominator'] == 4
    assert report['coaching']['numerator'] == 1
    assert request(campaign['admin'], 'GET', '/usage')['request_count'] == 0
    assert request(learner, 'GET', f"/learning/sessions/{followup['id']}")['result'] == followup['result']


def test_false_positives_and_negative_improvement(campaign):
    baseline = complete(campaign, begin(campaign))
    request(campaign['learner'], 'POST', f"/learning/sessions/{baseline['id']}/coaching")
    followup = request(campaign['learner'], 'POST', f"/learning/assignments/{campaign['assignment']['id']}/start", json={'phase': 'followup'})
    complete(campaign, followup, verify=False, false_positive=True)
    report = request(campaign['admin'], 'GET', '/reports')
    assert report['mean_change'] == -75
    assert report['false_positives'] == {'numerator': 1, 'denominator': 2, 'percent': 50.0}


def test_idempotence_reply_limits_and_final_classification(campaign):
    exercise = begin(campaign); scenario = campaign['scenarios'][0]; key = str(uuid4())
    first = action(campaign, exercise, scenario, 'reply', key)
    repeat = action(campaign, exercise, scenario, 'reply', key)
    assert repeat['messages'][0]['replies'] == first['messages'][0]['replies']
    action(campaign, exercise, scenario, 'inspect', key, 409)
    action(campaign, exercise, scenario, 'reply')
    action(campaign, exercise, scenario, 'reply', status=409)
    action(campaign, exercise, scenario, 'report')
    action(campaign, exercise, scenario, 'verify', status=409)
    with SessionLocal() as db:
        assert len(list(db.scalars(select(ActionEvent).where(ActionEvent.request_id == key)))) == 1


@pytest.mark.parametrize('end', ['stop', 'withdraw', 'expire', 'cancel', 'complete'])
def test_all_terminal_paths_debrief_and_no_completed_score(campaign, end):
    exercise = begin(campaign); learner = campaign['learner']; id = exercise['id']
    if end == 'stop':
        request(learner, 'POST', f'/learning/sessions/{id}/stop')
    elif end == 'withdraw':
        request(learner, 'POST', f"/learning/assignments/{campaign['assignment']['id']}/consent", json={'decision': 'withdrawn'})
        request(learner, 'POST', f"/learning/assignments/{campaign['assignment']['id']}/consent", 409, json={'decision': 'granted'})
    elif end == 'expire':
        with SessionLocal.begin() as db:
            db.get(Exercise, id).deadline = now() - timedelta(seconds=1)
    else:
        request(campaign['trainer'], 'POST', f"/campaigns/{campaign['row']['id']}/transition", json={'action': end})
    action(campaign, exercise, campaign['scenarios'][0], 'report', status=409)
    result = request(learner, 'GET', f'/learning/sessions/{id}')
    assert result['status'] != 'active' and result['result']['score'] is None
    assert len(result['result']['items']) == 2
    resumed = request(learner, 'POST', f"/learning/assignments/{campaign['assignment']['id']}/start", json={})
    assert resumed['id'] == id and resumed['status'] != 'active'
    assert request(campaign['admin'], 'GET', '/reports')['completed_exercises'] == 0


def test_refusal_is_final_and_not_overridable(campaign):
    path = f"/learning/assignments/{campaign['assignment']['id']}/consent"
    request(campaign['learner'], 'POST', path, json={'decision': 'refused'})
    request(campaign['learner'], 'POST', path, 409, json={'decision': 'granted'})
    request(campaign['trainer'], 'POST', path, 403, json={'decision': 'granted'})


def test_concurrent_stop_and_action_are_serialized(campaign):
    exercise = begin(campaign); path = f"/api/v1/learning/sessions/{exercise['id']}"
    with ThreadPoolExecutor(max_workers=2) as pool:
        stop = pool.submit(campaign['learner'].post, path + '/stop')
        event = pool.submit(campaign['learner'].post, path + '/actions', json={'scenario_id': campaign['scenarios'][0]['id'], 'action': 'inspect', 'request_id': str(uuid4())})
        assert stop.result(timeout=15).status_code == 200
        assert event.result(timeout=15).status_code in (200, 409)
    result = request(campaign['learner'], 'GET', f"/learning/sessions/{exercise['id']}")
    assert result['status'] == 'stopped'
    with SessionLocal() as db:
        ended = db.get(Exercise, exercise['id']).ended_at
        assert all(e.created_at <= ended for e in db.scalars(select(ActionEvent)))


def test_approval_immutability_and_revocation_before_launch(campaign):
    trainer = campaign['trainer']; admin = campaign['admin']; row = campaign['row']; scenario = campaign['scenarios'][0]
    request(trainer, 'PUT', f"/campaigns/{row['id']}", 409, json=campaign['payload'])
    request(trainer, 'POST', f"/campaigns/{row['id']}/transition", 409, json={'action': 'revise'})
    payload = {k: scenario[k] for k in ('title', 'objective', 'difficulty', 'suspicious', 'verification_required', 'policy_id', 'variants')}
    request(trainer, 'PUT', f"/scenarios/{scenario['id']}", 409, json=payload)
    revision = request(trainer, 'POST', f"/scenarios/{scenario['id']}/transition", json={'action': 'revise'})
    assert revision['version'] == 2 and revision['status'] == 'draft'
    draft = request(trainer, 'POST', '/campaigns', json=campaign['payload'])
    request(trainer, 'POST', f"/campaigns/{draft['id']}/transition", json={'action': 'submit'})
    request(trainer, 'POST', f"/campaigns/{draft['id']}/transition", 403, json={'action': 'approve'})
    request(admin, 'POST', f"/campaigns/{draft['id']}/transition", json={'action': 'approve'})
    request(trainer, 'POST', f"/scenarios/{scenario['id']}/transition", json={'action': 'archive'})
    request(trainer, 'POST', f"/campaigns/{draft['id']}/transition", 409, json={'action': 'start'})


def test_retention_and_participant_erasure(campaign, world):
    baseline = complete(campaign, begin(campaign))
    participant = world['users'][('test-alpha', 'participant')]
    request(campaign['admin'], 'DELETE', f'/organizations/me/users/{participant.id}/data', 409)
    request(campaign['trainer'], 'POST', f"/campaigns/{campaign['row']['id']}/transition", json={'action': 'complete'})
    exported = request(campaign['learner'], 'GET', f'/organizations/me/users/{participant.id}/export')
    assert exported['exercises'][0]['result']['score'] == 100
    with SessionLocal.begin() as db:
        db.get(Campaign, campaign['row']['id']).due_at = now() - timedelta(days=400)
    assert request(campaign['admin'], 'POST', '/organizations/me/maintenance')['assignments_removed'] == 0
    with SessionLocal.begin() as db:
        db.get(Campaign, campaign['row']['id']).ended_at = now() - timedelta(days=181)
    assert request(campaign['admin'], 'POST', '/organizations/me/maintenance')['assignments_removed'] == 1
    with SessionLocal() as db:
        assert db.get(Exercise, baseline['id']) is None
        assert db.get(Assignment, campaign['assignment']['id']) is None
    request(campaign['learner'], 'DELETE', f'/organizations/me/users/{participant.id}/data')
    request(campaign['learner'], 'GET', '/auth/session', 401)
    with SessionLocal() as db:
        assert not list(db.scalars(select(AuditEvent).where(AuditEvent.actor_id == participant.id)))
