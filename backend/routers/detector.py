"""Local detector requests, separate from assessment scoring and provider accounting."""
from uuid import UUID
from fastapi import APIRouter, Depends, Query
from core.database import get_db
from core.security import admin, current_user, learner, lock_org, public, scoped, staff, writer
from models import DetectorEvaluation
from schemas import DetectorAnalyzeIn, DetectorBatchIn, DetectorReviewIn
from services import detector

router = APIRouter(prefix='/api/v1', tags=['Offline detector'])


@router.get('/detector/status')
def status(user=Depends(current_user)):
    return detector.status()


@router.get('/detector/evaluations')
def evaluations(offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=200), user=Depends(staff), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    query = scoped(db, DetectorEvaluation, user.organization_id).order_by(DetectorEvaluation.created_at.desc(), DetectorEvaluation.id)
    return [public(row) for row in db.scalars(query.offset(offset).limit(limit))]


@router.post('/detector/evaluations')
def evaluate(payload: DetectorAnalyzeIn, user=Depends(writer), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    return detector.evaluate_reviewed(db, user)


@router.post('/scenarios/{id}/detector-review')
def review(id: UUID, payload: DetectorReviewIn, user=Depends(admin), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    return detector.review_scenario(db, user, id, payload)


@router.get('/learning/sessions/{id}/detector')
def results(id: UUID, user=Depends(learner), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    exercise, assignment = detector.learner_context(db, user, id)
    return detector.session_results(db, user, exercise, assignment)


@router.post('/learning/sessions/{id}/detector')
def analyze(id: UUID, payload: DetectorAnalyzeIn, user=Depends(learner), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    exercise, assignment = detector.learner_context(db, user, id)
    detector.analyze_exercise(db, user, exercise, assignment, detector.bundle_required())
    return detector.session_results(db, user, exercise, assignment)


@router.post('/campaigns/{id}/detector-analysis')
def batch(id: UUID, payload: DetectorBatchIn, user=Depends(writer), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    return detector.analyze_campaign(db, user, id, payload.limit)


@router.get('/campaigns/{id}/detector-results')
def campaign(id: UUID, offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=200), user=Depends(staff), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    return detector.campaign_results(db, user, id, offset, limit)
