"""Explicit local retention and participant data controls."""
import secrets
from datetime import timedelta
from fastapi import HTTPException
from sqlalchemy import delete, update
from core.database import now
from core.security import audit, hasher, public, scoped, user_public
from models import ActionEvent, Assignment, AuditEvent, AuthSession, Campaign, ConsentRecord, DetectorPrediction, Exercise, Organization, User


def export_participant(db, user):
    assignments = list(db.scalars(scoped(db, Assignment, user.organization_id).where(Assignment.user_id == user.id)))
    ids = [a.id for a in assignments]
    exercises = list(db.scalars(scoped(db, Exercise, user.organization_id).where(Exercise.assignment_id.in_(ids))))
    return {'participant': user_public(user), 'assignments': [public(a) for a in assignments],
            'exercises': [public(e) for e in exercises],
            'detector_predictions': [public(p) for p in db.scalars(scoped(db, DetectorPrediction, user.organization_id).where(DetectorPrediction.assignment_id.in_(ids)))],
            'consent': [public(c) for c in db.scalars(scoped(db, ConsentRecord, user.organization_id).where(ConsentRecord.assignment_id.in_(ids)))],
            'events': [public(e) for e in db.scalars(scoped(db, ActionEvent, user.organization_id).where(ActionEvent.exercise_id.in_([e.id for e in exercises])))]}


def purge_assignments(db, organization_id, ids):
    exercise_ids = list(db.scalars(scoped(db, Exercise, organization_id).with_only_columns(Exercise.id).where(Exercise.assignment_id.in_(ids))))
    for model, predicate in ((DetectorPrediction, DetectorPrediction.assignment_id.in_(ids)),
                             (ActionEvent, ActionEvent.exercise_id.in_(exercise_ids)), (Exercise, Exercise.id.in_(exercise_ids)),
                             (ConsentRecord, ConsentRecord.assignment_id.in_(ids)), (Assignment, Assignment.id.in_(ids))):
        db.execute(delete(model).where(model.organization_id == organization_id, predicate))


def erase_participant(db, actor, target):
    if target.role != 'participant':
        raise HTTPException(409, 'This data control is for participant accounts only.')
    assignments = list(db.scalars(scoped(db, Assignment, target.organization_id).where(Assignment.user_id == target.id)))
    for assignment in assignments:
        campaign = db.get(Campaign, assignment.campaign_id)
        if campaign.status == 'running' and assignment.consent not in ('withdrawn', 'refused'):
            raise HTTPException(409, 'Withdraw consent or stop active campaigns before deletion.')
    assignment_ids = [a.id for a in assignments]
    exercise_ids = list(db.scalars(scoped(db, Exercise, target.organization_id).with_only_columns(Exercise.id).where(Exercise.assignment_id.in_(assignment_ids))))
    pseudonym = 'erased:' + secrets.token_hex(12)
    purge_assignments(db, target.organization_id, assignment_ids)
    db.execute(delete(AuthSession).where(AuthSession.organization_id == target.organization_id, AuthSession.user_id == target.id))
    audit(db, actor, 'participant.data_erased', pseudonym)
    db.flush()
    db.execute(update(AuditEvent).where(AuditEvent.organization_id == target.organization_id, AuditEvent.actor_id == target.id).values(actor_id=pseudonym, details={}))
    db.execute(update(AuditEvent).where(AuditEvent.organization_id == target.organization_id, AuditEvent.subject_id.in_([target.id, *assignment_ids, *exercise_ids])).values(subject_id=pseudonym, details={}))
    target.name, target.email, target.active, target.department_id = 'Deleted participant', secrets.token_hex(16) + '@deleted.invalid', False, None
    target.password_hash = hasher.hash(secrets.token_urlsafe(48))


def maintain(db, actor):
    from services.campaigns import reconcile_campaign
    org = db.get(Organization, actor.organization_id)
    for campaign in db.scalars(scoped(db, Campaign, org.id)):
        reconcile_campaign(db, campaign, actor)
    cutoff = now() - timedelta(days=org.retention_days)
    ids = list(db.scalars(scoped(db, Assignment, org.id).join(Campaign, Assignment.campaign_id == Campaign.id).with_only_columns(Assignment.id).where(
        Campaign.status.in_(['completed', 'cancelled']), Campaign.ended_at < cutoff)))
    purge_assignments(db, org.id, ids)
    audit_delete = delete(AuditEvent).where(AuditEvent.organization_id == org.id, AuditEvent.created_at < now() - timedelta(days=org.audit_retention_days))
    if org.demo and org.slug == 'demo-alpha':
        from services.seed import ready_demo_marker_filter
        audit_delete = audit_delete.where(ready_demo_marker_filter().is_not(True))
    db.execute(audit_delete)
    db.execute(delete(AuthSession).where(AuthSession.organization_id == org.id, AuthSession.expires_at < now()))
    audit(db, actor, 'retention.executed', details={'assignments_removed': len(ids)})
    return {'assignments_removed': len(ids)}
