from fastapi import APIRouter, Depends, Query
from core.database import get_db
from core.security import public, scoped, staff
from models import AuditEvent

router = APIRouter(prefix='/api/v1/audit', tags=['Audit'])


@router.get('')
def listing(offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=200), user=Depends(staff), db=Depends(get_db, scope='function')):
    return [public(x) for x in db.scalars(scoped(db, AuditEvent, user.organization_id).order_by(AuditEvent.created_at.desc()).offset(offset).limit(limit))]
