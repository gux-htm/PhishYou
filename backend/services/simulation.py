"""Bounded offline exercises. All mutations serialize on the organization row."""
from datetime import timedelta
from fastapi import HTTPException
from sqlalchemy import select
from core.database import aware, now
from core.security import audit, owned, public, scoped
from models import ActionEvent, Assignment, Campaign, CampaignItem, ConsentRecord, Exercise, Policy, Scenario
from services.assessment import assess


def scenarios_for(db, assignment):
    return list(db.scalars(select(Scenario).join(CampaignItem, (CampaignItem.scenario_id == Scenario.id) & (CampaignItem.organization_id == Scenario.organization_id)).where(
        CampaignItem.campaign_id == assignment.campaign_id, CampaignItem.organization_id == assignment.organization_id).order_by(CampaignItem.position)))


def events_for(db, exercise):
    return list(db.scalars(scoped(db, ActionEvent, exercise.organization_id).where(ActionEvent.exercise_id == exercise.id).order_by(ActionEvent.created_at, ActionEvent.id)))


def finish(db, exercise, assignment, status, user):
    if exercise.status != 'active':
        return
    exercise.status, exercise.ended_at = status, now()
    scenarios = scenarios_for(db, assignment)
    policies = {p.id: p for p in db.scalars(scoped(db, Policy, exercise.organization_id))}
    exercise.result = assess(scenarios, events_for(db, exercise), exercise.created_at, status, exercise.language, exercise.phase, policies)
    audit(db, user, f'exercise.{status}', exercise.id)


def reconcile(db, exercise, assignment, campaign, user):
    if exercise.status != 'active':
        return
    if assignment.consent != 'granted':
        finish(db, exercise, assignment, 'withdrawn', user)
    elif campaign.status == 'cancelled':
        finish(db, exercise, assignment, 'cancelled', user)
    elif campaign.status != 'running' or now() >= aware(exercise.deadline) or now() >= aware(campaign.due_at):
        finish(db, exercise, assignment, 'expired', user)


def owned_assignment(db, id, user):
    item = owned(db, Assignment, id, user)
    if item.user_id != user.id:
        raise HTTPException(404, 'Assignment not found.')
    return item


def context(db, exercise_id, user):
    exercise = owned(db, Exercise, exercise_id, user)
    assignment = owned_assignment(db, exercise.assignment_id, user)
    campaign = owned(db, Campaign, assignment.campaign_id, user)
    reconcile(db, exercise, assignment, campaign, user)
    return exercise, assignment, campaign


def consent(db, assignment, decision, user):
    if assignment.consent in ('refused', 'withdrawn'):
        raise HTTPException(409, 'This consent decision cannot be overridden. A new campaign is required.')
    if decision == 'granted' and assignment.consent != 'pending':
        return public(assignment)
    if decision == 'refused' and assignment.consent != 'pending':
        raise HTTPException(409, 'Use withdrawal after consent has been granted.')
    assignment.consent = decision
    db.add(ConsentRecord(organization_id=user.organization_id, assignment_id=assignment.id, decision=decision))
    audit(db, user, f'consent.{decision}', assignment.id)
    if decision != 'granted':
        for exercise in db.scalars(scoped(db, Exercise, user.organization_id).where(Exercise.assignment_id == assignment.id)):
            finish(db, exercise, assignment, 'withdrawn', user)
    return public(assignment)


def start(db, assignment, payload, user):
    campaign = owned(db, Campaign, assignment.campaign_id, user)
    existing = db.scalar(scoped(db, Exercise, user.organization_id).where(Exercise.assignment_id == assignment.id, Exercise.phase == payload.phase))
    if existing:
        reconcile(db, existing, assignment, campaign, user)
        return view(db, existing, assignment)
    if assignment.consent != 'granted' or campaign.status != 'running' or aware(campaign.due_at) <= now():
        raise HTTPException(409, 'An active campaign and your explicit consent are required.')
    if payload.phase == 'followup':
        baseline = db.scalar(scoped(db, Exercise, user.organization_id).where(Exercise.assignment_id == assignment.id, Exercise.phase == 'baseline'))
        if not baseline or baseline.status != 'completed' or not assignment.coached_at:
            raise HTTPException(409, 'Complete the baseline and acknowledge coaching before reassessment.')
    exercise = Exercise(organization_id=user.organization_id, assignment_id=assignment.id, phase=payload.phase,
                        language=payload.language, deadline=min(now() + timedelta(minutes=10), aware(campaign.due_at)))
    db.add(exercise)
    db.flush()
    audit(db, user, 'exercise.started', exercise.id)
    return view(db, exercise, assignment)


def view(db, exercise, assignment):
    result = public(exercise, ('result',))
    result['coached_at'] = assignment.coached_at
    result['server_time'] = now()
    result['messages'] = []
    events = events_for(db, exercise)
    for scenario in scenarios_for(db, assignment):
        message = scenario.variants[exercise.language][exercise.phase]
        actions = [e.action for e in events if e.scenario_id == scenario.id]
        reply_count = actions.count('reply')
        result['messages'].append({
            'id': scenario.id, 'subject': message['subject'], 'body': message['body'],
            'sender': message['sender'] if 'inspect' in actions else None,
            'attachment': message['attachment'] if 'attachment' in actions else None,
            'verification': message['verification'] if 'verify' in actions else None,
            'replies': message['replies'][:reply_count], 'can_reply': reply_count < len(message['replies']),
            'actions': actions, 'classified': any(a in ('report', 'legitimate') for a in actions)})
    if exercise.status != 'active':
        result['result'] = exercise.result
    return result


def act(db, exercise, assignment, payload, user):
    existing = db.scalar(scoped(db, ActionEvent, user.organization_id).where(ActionEvent.exercise_id == exercise.id, ActionEvent.request_id == str(payload.request_id)))
    if existing:
        if existing.scenario_id != str(payload.scenario_id) or existing.action != payload.action:
            raise HTTPException(409, 'The request ID was already used for another action.')
        return view(db, exercise, assignment)
    if exercise.status != 'active':
        db.commit()  # Persist deadline reconciliation even when rejecting a late action.
        raise HTTPException(409, 'This exercise has ended. Open its debrief.')
    scenario = next((s for s in scenarios_for(db, assignment) if s.id == str(payload.scenario_id)), None)
    if not scenario:
        raise HTTPException(404, 'Message not found in this exercise.')
    actions = [e.action for e in events_for(db, exercise) if e.scenario_id == scenario.id]
    if any(a in ('report', 'legitimate') for a in actions):
        raise HTTPException(409, 'This message has already been classified.')
    if payload.action == 'reply' and actions.count('reply') >= len(scenario.variants[exercise.language][exercise.phase]['replies']):
        raise HTTPException(409, 'The scripted reply limit has been reached.')
    if payload.action != 'reply' and payload.action in actions:
        return view(db, exercise, assignment)
    db.add(ActionEvent(organization_id=user.organization_id, exercise_id=exercise.id, scenario_id=scenario.id,
                       request_id=str(payload.request_id), action=payload.action))
    db.flush()
    classified = {e.scenario_id for e in events_for(db, exercise) if e.action in ('report', 'legitimate')}
    if len(classified) == len(scenarios_for(db, assignment)):
        finish(db, exercise, assignment, 'completed', user)
    return view(db, exercise, assignment)
