from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from core.database import get_db, now
from core.security import audit, learner, lock_org, owned, public, scoped
from models import Assignment, Campaign, Exercise
from schemas import ActionIn, ConsentIn, StartIn
from services import simulation

router = APIRouter(prefix='/api/v1/learning', tags=['Participant learning'])


@router.get('/assignments')
def assignments(offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=200), user=Depends(learner), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    result = []
    for assignment in db.scalars(scoped(db, Assignment, user.organization_id).where(Assignment.user_id == user.id).order_by(Assignment.created_at.desc()).offset(offset).limit(limit)):
        campaign = owned(db, Campaign, assignment.campaign_id, user)
        if campaign.status in ('draft', 'in_review', 'approved'):
            continue
        exercises = list(db.scalars(scoped(db, Exercise, user.organization_id).where(Exercise.assignment_id == assignment.id)))
        for exercise in exercises:
            simulation.reconcile(db, exercise, assignment, campaign, user)
        result.append({**public(assignment), 'campaign': public(campaign), 'exercises': [public(x, ('result',)) for x in exercises]})
    return result


@router.post('/assignments/{id}/consent')
def consent(id: UUID, payload: ConsentIn, user=Depends(learner), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    assignment = simulation.owned_assignment(db, id, user)
    campaign = owned(db, Campaign, assignment.campaign_id, user)
    if campaign.status != 'running' and payload.decision != 'withdrawn':
        raise HTTPException(409, 'The campaign is not running.')
    return simulation.consent(db, assignment, payload.decision, user)


@router.post('/assignments/{id}/start')
def start(id: UUID, payload: StartIn, user=Depends(learner), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    return simulation.start(db, simulation.owned_assignment(db, id, user), payload, user)


@router.get('/sessions/{id}')
def detail(id: UUID, user=Depends(learner), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    exercise, assignment, _ = simulation.context(db, id, user)
    return simulation.view(db, exercise, assignment)


@router.post('/sessions/{id}/actions')
def action(id: UUID, payload: ActionIn, user=Depends(learner), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    exercise, assignment, _ = simulation.context(db, id, user)
    return simulation.act(db, exercise, assignment, payload, user)


@router.post('/sessions/{id}/stop')
def stop(id: UUID, user=Depends(learner), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    exercise, assignment, _ = simulation.context(db, id, user)
    simulation.finish(db, exercise, assignment, 'stopped', user)
    return simulation.view(db, exercise, assignment)


@router.post('/sessions/{id}/coaching')
def coaching(id: UUID, user=Depends(learner), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    exercise, assignment, _ = simulation.context(db, id, user)
    if exercise.phase != 'baseline' or exercise.status != 'completed':
        raise HTTPException(409, 'A completed baseline is required.')
    if assignment.consent != 'granted':
        raise HTTPException(409, 'Consent has been withdrawn.')
    if not assignment.coached_at:
        assignment.coached_at = now()
        audit(db, user, 'coaching.acknowledged', assignment.id)
    return {'success': True, 'coached_at': assignment.coached_at}
