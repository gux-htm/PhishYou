import secrets
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, func, select
from core.database import get_db
from core.security import admin, audit, current_user, hasher, lock_org, owned, public, scoped, staff, user_public
from models import AuthSession, Department, Organization, User
from schemas import DepartmentIn, OrganizationIn, UserIn, UserUpdate
from services.retention import erase_participant, export_participant, maintain
from services.reporting import report

router = APIRouter(prefix='/api/v1/organizations/me', tags=['Organization'])


@router.get('')
def organization(user=Depends(current_user), db=Depends(get_db, scope='function')):
    return public(db.get(Organization, user.organization_id))


@router.put('')
def update_organization(payload: OrganizationIn, user=Depends(admin), db=Depends(get_db, scope='function')):
    org = lock_org(db, user)
    for key, value in payload.model_dump().items():
        setattr(org, key, value)
    audit(db, user, 'organization.updated')
    return public(org)


@router.get('/departments')
def departments(user=Depends(staff), db=Depends(get_db, scope='function')):
    return [public(x) for x in db.scalars(scoped(db, Department, user.organization_id).order_by(Department.name).limit(200))]


@router.post('/departments')
def create_department(payload: DepartmentIn, user=Depends(admin), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    row = Department(organization_id=user.organization_id, name=payload.name)
    db.add(row)
    db.flush()
    audit(db, user, 'department.created', row.id)
    return public(row)


@router.get('/users')
def users(offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=200), user=Depends(staff), db=Depends(get_db, scope='function')):
    return [user_public(x) for x in db.scalars(scoped(db, User, user.organization_id).order_by(User.created_at).offset(offset).limit(limit))]


@router.post('/users')
def create_user(payload: UserIn, user=Depends(admin), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    if payload.department_id:
        owned(db, Department, payload.department_id, user)
    password = secrets.token_urlsafe(18)
    target = User(organization_id=user.organization_id, password_hash=hasher.hash(password), **payload.model_dump(mode='json'))
    target.email = target.email.lower()
    db.add(target)
    db.flush()
    audit(db, user, 'user.created', target.id)
    return {'user': user_public(target), 'temporary_password': password}


def protect_last_admin(db, target):
    if target.role == 'admin' and target.active:
        count = db.scalar(select(func.count()).select_from(User).where(User.organization_id == target.organization_id, User.role == 'admin', User.active.is_(True)))
        if count <= 1:
            raise HTTPException(409, 'Keep at least one active administrator.')


@router.put('/users/{id}')
def update_user(id: UUID, payload: UserUpdate, user=Depends(admin), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    target = owned(db, User, id, user)
    if not payload.active or payload.role != 'admin':
        protect_last_admin(db, target)
    if payload.department_id:
        owned(db, Department, payload.department_id, user)
    changed_access = payload.role != target.role or not payload.active
    for key, value in payload.model_dump(mode='json').items():
        setattr(target, key, value)
    if changed_access:
        db.execute(delete(AuthSession).where(AuthSession.organization_id == user.organization_id, AuthSession.user_id == target.id))
    audit(db, user, 'user.updated', target.id)
    return user_public(target)


@router.post('/users/{id}/reset-password')
def reset_password(id: UUID, user=Depends(admin), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    target = owned(db, User, id, user)
    password = secrets.token_urlsafe(18)
    target.password_hash, target.must_change_password = hasher.hash(password), True
    db.execute(delete(AuthSession).where(AuthSession.organization_id == user.organization_id, AuthSession.user_id == target.id))
    audit(db, user, 'user.password_reset', target.id)
    return {'temporary_password': password}


@router.get('/users/{id}/profile')
def profile(id: UUID, user=Depends(staff), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    target = owned(db, User, id, user)
    return {'user': user_public(target), 'report': report(db, user, participant_id=target.id)}


@router.get('/users/{id}/export')
def export(id: UUID, user=Depends(current_user), db=Depends(get_db, scope='function')):
    target = owned(db, User, id, user)
    if user.id != target.id and user.role != 'admin':
        raise HTTPException(403, 'Only your own data or administrator exports are permitted.')
    audit(db, user, 'participant.exported', target.id)
    return export_participant(db, target)


@router.delete('/users/{id}/data')
def erase(id: UUID, user=Depends(current_user), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    target = owned(db, User, id, user)
    if user.id != target.id and user.role != 'admin':
        raise HTTPException(403, 'Only your own data or administrator deletion is permitted.')
    erase_participant(db, user, target)
    return {'success': True}


@router.post('/maintenance')
def maintenance(user=Depends(admin), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    return maintain(db, user)
