from uuid import UUID
from fastapi import APIRouter, Depends, Query
from core.database import get_db
from core.security import owned, public, scoped, staff, writer
from models import Policy
from schemas import PolicyIn, TransitionIn
from services.content import save_content, transition

router = APIRouter(prefix='/api/v1/policies', tags=['Policies'])


@router.get('')
def listing(offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=200), user=Depends(staff), db=Depends(get_db, scope='function')):
    return [public(x) for x in db.scalars(scoped(db, Policy, user.organization_id).order_by(Policy.created_at.desc()).offset(offset).limit(limit))]


@router.get('/{id}')
def detail(id: UUID, user=Depends(staff), db=Depends(get_db, scope='function')):
    return public(owned(db, Policy, id, user))


@router.post('')
def create(payload: PolicyIn, user=Depends(writer), db=Depends(get_db, scope='function')):
    return save_content(db, user, Policy, payload)


@router.put('/{id}')
def update(id: UUID, payload: PolicyIn, user=Depends(writer), db=Depends(get_db, scope='function')):
    return save_content(db, user, Policy, payload, id)


@router.post('/{id}/transition')
def change(id: UUID, payload: TransitionIn, user=Depends(writer), db=Depends(get_db, scope='function')):
    return transition(db, user, Policy, id, payload.action)
