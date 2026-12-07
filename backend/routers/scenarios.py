from uuid import UUID
from fastapi import APIRouter, Depends, Query
from core.database import get_db
from core.security import owned, public, scoped, staff, writer
from models import Scenario
from schemas import ScenarioIn, TransitionIn
from services.content import save_content, transition

router = APIRouter(prefix='/api/v1/scenarios', tags=['Scenarios'])


@router.get('')
def listing(offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=200), user=Depends(staff), db=Depends(get_db, scope='function')):
    return [public(x) for x in db.scalars(scoped(db, Scenario, user.organization_id).order_by(Scenario.created_at.desc()).offset(offset).limit(limit))]


@router.get('/{id}')
def detail(id: UUID, user=Depends(staff), db=Depends(get_db, scope='function')):
    return public(owned(db, Scenario, id, user))


@router.post('')
def create(payload: ScenarioIn, user=Depends(writer), db=Depends(get_db, scope='function')):
    return save_content(db, user, Scenario, payload)


@router.put('/{id}')
def update(id: UUID, payload: ScenarioIn, user=Depends(writer), db=Depends(get_db, scope='function')):
    return save_content(db, user, Scenario, payload, id)


@router.post('/{id}/transition')
def change(id: UUID, payload: TransitionIn, user=Depends(writer), db=Depends(get_db, scope='function')):
    return transition(db, user, Scenario, id, payload.action)
