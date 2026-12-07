"""Approved, version-pinned campaign execution and deadline reconciliation."""
from fastapi import HTTPException
from sqlalchemy import delete
from core.database import aware, now
from core.security import audit, lock_org, owned, public, scoped
from models import Assignment, Campaign, CampaignItem, Exercise, Scenario, User
from services.simulation import finish, reconcile, scenarios_for
from services.content import validate_policy


def reconcile_campaign(db, campaign, user):
    assignments = list(db.scalars(scoped(db, Assignment, user.organization_id).where(Assignment.campaign_id == campaign.id)))
    for assignment in assignments:
        for exercise in db.scalars(scoped(db, Exercise, user.organization_id).where(Exercise.assignment_id == assignment.id)):
            reconcile(db, exercise, assignment, campaign, user)
    if campaign.status == 'running' and aware(campaign.due_at) <= now():
        campaign.status, campaign.ended_at = 'completed', now()
        audit(db, user, 'campaign.deadline_reached', campaign.id)
    return assignments


def save(db, user, payload, id=None):
    lock_org(db, user)
    if len(set(payload.scenario_ids)) != len(payload.scenario_ids) or len(set(payload.participant_ids)) != len(payload.participant_ids):
        raise HTTPException(400, 'Duplicate scenarios or participants are not allowed.')
    scenarios = [owned(db, Scenario, s, user) for s in payload.scenario_ids]
    if any(s.status != 'approved' for s in scenarios) or {s.suspicious for s in scenarios} != {True, False}:
        raise HTTPException(409, 'Choose approved suspicious and legitimate scenarios.')
    participants = [owned(db, User, u, user) for u in payload.participant_ids]
    if any(not p.active or p.role != 'participant' for p in participants):
        raise HTTPException(400, 'Only active participants may be assigned.')
    if aware(payload.due_at) <= now():
        raise HTTPException(400, 'The due date must be in the future.')
    if id:
        campaign = owned(db, Campaign, id, user)
        if campaign.status != 'draft':
            raise HTTPException(409, 'Only a draft campaign can be edited.')
        if user.role != 'admin' and campaign.author_id != user.id:
            raise HTTPException(403, 'Only the author or an administrator may edit this campaign.')
        db.execute(delete(CampaignItem).where(CampaignItem.campaign_id == campaign.id, CampaignItem.organization_id == user.organization_id))
        db.execute(delete(Assignment).where(Assignment.campaign_id == campaign.id, Assignment.organization_id == user.organization_id))
    else:
        campaign = Campaign(organization_id=user.organization_id, author_id=user.id)
        db.add(campaign)
    campaign.name, campaign.due_at, campaign.authorized = payload.name, payload.due_at, payload.authorized
    campaign.author_id = user.id
    db.flush()
    for position, scenario in enumerate(scenarios):
        db.add(CampaignItem(organization_id=user.organization_id, campaign_id=campaign.id, scenario_id=scenario.id, position=position))
    for participant in participants:
        db.add(Assignment(organization_id=user.organization_id, campaign_id=campaign.id, user_id=participant.id))
    audit(db, user, 'campaign.saved', campaign.id)
    return public(campaign)


def set_authorization(db, user, id, authorized):
    """Record a real actor's draft-only attestation without editing authorship."""
    lock_org(db, user)
    campaign = owned(db, Campaign, id, user)
    if campaign.status != 'draft':
        raise HTTPException(409, 'Return to draft before changing authorization.')
    if user.role != 'admin' and (user.role != 'trainer' or campaign.author_id != user.id):
        raise HTTPException(403, 'Only the author or an administrator may attest authorization.')
    if campaign.authorized != authorized:
        campaign.authorized = authorized
        audit(db, user, 'campaign.authorization_attested' if authorized else 'campaign.authorization_revoked',
              campaign.id, {'authorized': authorized, 'attestation_version': 'training-authorization-v1'})
    return public(campaign)


def transition(db, user, id, action):
    lock_org(db, user)
    campaign = owned(db, Campaign, id, user)
    assignments = reconcile_campaign(db, campaign, user)
    if action != 'approve' and user.role != 'admin' and campaign.author_id != user.id:
        raise HTTPException(403, 'Only the author or an administrator may transition this campaign.')
    if action in ('submit', 'approve', 'start'):
        if aware(campaign.due_at) <= now():
            raise HTTPException(409, 'Set a future campaign due date before approval or launch.')
        scenarios = scenarios_for(db, assignments[0]) if assignments else []
        if len(scenarios) < 2 or any(s.status != 'approved' for s in scenarios) or {s.suspicious for s in scenarios} != {True, False}:
            raise HTTPException(409, 'Campaign content must still be approved and include both message types.')
        for scenario in scenarios:
            validate_policy(db, user, public(scenario))
        for assignment in assignments:
            participant = owned(db, User, assignment.user_id, user)
            if not participant.active or participant.role != 'participant':
                raise HTTPException(409, 'Return to draft and update unavailable participants.')
    if action == 'submit' and campaign.status == 'draft':
        if not campaign.authorized:
            raise HTTPException(409, 'Documented training authorization is required.')
        campaign.status = 'in_review'
    elif action == 'approve' and campaign.status == 'in_review':
        if user.role != 'admin' or user.id == campaign.author_id:
            raise HTTPException(403, 'A different administrator must approve this campaign.')
        campaign.status, campaign.approved_by = 'approved', user.id
    elif action == 'revise' and campaign.status in ('in_review', 'approved'):
        campaign.status, campaign.approved_by = 'draft', None
    elif action == 'start' and campaign.status == 'approved' and aware(campaign.due_at) > now():
        campaign.status = 'running'
    elif action in ('complete', 'cancel') and campaign.status not in ('completed', 'cancelled'):
        if action == 'complete' and campaign.status != 'running':
            raise HTTPException(409, 'Only a running campaign can be completed.')
        campaign.status = 'completed' if action == 'complete' else 'cancelled'
        campaign.ended_at = now()
        for assignment in assignments:
            for exercise in db.scalars(scoped(db, Exercise, user.organization_id).where(Exercise.assignment_id == assignment.id)):
                finish(db, exercise, assignment, 'cancelled' if action == 'cancel' else 'stopped', user)
    else:
        raise HTTPException(409, 'Invalid campaign transition.')
    audit(db, user, f'campaign.{action}', campaign.id)
    return public(campaign)
