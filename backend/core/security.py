"""Cookie sessions, CSRF, tenant scoping, and least-privilege dependencies."""
import hashlib
import os
import secrets
from datetime import timedelta
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from core.database import aware, get_db, now
from models import AuthSession, AuditEvent, Organization, User

hasher = PasswordHasher()
COOKIE = os.getenv('SESSION_COOKIE_NAME', 'phishyou_session')
LOCAL = os.getenv('LOCAL_DEVELOPMENT', 'false').lower() == 'true'
ORIGINS = set(os.getenv('ALLOWED_ORIGINS', 'http://localhost:8000,http://127.0.0.1:8000,http://localhost:5173,http://127.0.0.1:5173').split(','))


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def verify_password(hashed, value):
    try:
        return hasher.verify(hashed, value)
    except (VerificationError, InvalidHashError):
        return False


def audit(db, user, action, subject=None, details=None):
    db.add(AuditEvent(organization_id=user.organization_id, actor_id=user.id,
                      action=action, subject_id=subject, details=details or {}))


def scoped(db, model, organization_id):
    return select(model).where(model.organization_id == organization_id)


def owned(db, model, object_id, user, lock=False):
    query = scoped(db, model, user.organization_id).where(model.id == str(object_id))
    obj = db.scalar(query.with_for_update() if lock else query)
    if obj is None:
        raise HTTPException(404, 'Record not found.')
    return obj


def lock_org(db, user):
    return db.scalar(select(Organization).where(Organization.id == user.organization_id).with_for_update())


def check_origin(request):
    if request.headers.get('origin') not in ORIGINS:
        raise HTTPException(403, 'Request origin is not allowed.')


def current_user(request: Request, db=Depends(get_db, scope='function')):
    token = request.cookies.get(COOKIE)
    token_hash = digest(token) if token else None
    tenant_id = db.scalar(select(AuthSession.organization_id).where(AuthSession.token_hash == token_hash)) if token else None
    if not tenant_id:
        raise HTTPException(401, 'Sign in to continue.')
    # All authenticated requests lock the tenant before session writes or access checks.
    # Re-read after waiting: a concurrent revocation may have removed the session.
    db.scalar(select(Organization).where(Organization.id == tenant_id).with_for_update())
    session = db.scalar(select(AuthSession).where(AuthSession.token_hash == token_hash).execution_options(populate_existing=True))
    if not session or aware(session.expires_at) <= now() or aware(session.last_seen) + timedelta(minutes=30) <= now():
        raise HTTPException(401, 'Sign in to continue.')
    user = db.scalar(select(User).where(User.id == session.user_id, User.organization_id == session.organization_id, User.active.is_(True)))
    if not user:
        raise HTTPException(401, 'Account is unavailable.')
    if request.method not in ('GET', 'HEAD', 'OPTIONS'):
        check_origin(request)
        if not secrets.compare_digest(request.headers.get('x-csrf-token', ''), session.csrf_token):
            raise HTTPException(403, 'CSRF validation failed. Refresh and try again.')
    if user.must_change_password and request.url.path not in ('/api/v1/auth/session', '/api/v1/auth/password', '/api/v1/auth/logout'):
        raise HTTPException(403, 'Change your temporary password before continuing.')
    session.last_seen = now()
    request.state.auth_session = session
    return user


def roles(*allowed):
    def require(user=Depends(current_user)):
        if user.role not in allowed:
            raise HTTPException(403, 'Your role does not permit this action.')
        return user
    return require


staff = roles('admin', 'trainer', 'auditor')
writer = roles('admin', 'trainer')
admin = roles('admin')
learner = roles('participant')


def user_public(user):
    return {k: getattr(user, k) for k in ('id', 'name', 'email', 'role', 'active', 'department_id', 'must_change_password')}


def public(record, exclude=()):
    return {c.name: getattr(record, c.name) for c in record.__table__.columns if c.name not in exclude}


def optional_auth(request: Request, db=Depends(get_db, scope='function')):
    """
    Optional authentication dependency for public endpoints.
    Returns user if authenticated, None otherwise (doesn't raise 401).
    """
    try:
        return current_user(request, db)
    except HTTPException:
        return None
