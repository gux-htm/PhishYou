"""Actual authentication. No fallback or public account registration."""
import secrets
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from core.database import aware, get_db, now
from core.security import COOKIE, LOCAL, audit, check_origin, current_user, digest, hasher, public, user_public, verify_password
from models import AuthSession, LoginAttempt, Organization, User
from schemas import LoginIn, PasswordIn

router = APIRouter(prefix='/api/v1/auth', tags=['Authentication'])
DUMMY_HASH = hasher.hash(secrets.token_urlsafe(32))


@router.post('/login')
def login(payload: LoginIn, request: Request, response: Response, db=Depends(get_db, scope='function')):
    check_origin(request)
    # Separate account and IP buckets limit both distributed guessing and spraying.
    keys = sorted([digest('account:' + payload.organization.lower() + ':' + payload.email.lower()),
                   digest('ip:' + (request.client.host if request.client else 'unknown'))])
    for key in keys:
        db.execute(insert(LoginAttempt).values(key=key, count=0, window_start=now()).on_conflict_do_nothing())
        bucket = db.scalar(select(LoginAttempt).where(LoginAttempt.key == key).with_for_update())
        if aware(bucket.window_start) + timedelta(minutes=15) <= now():
            bucket.count, bucket.window_start = 0, now()
        if bucket.count >= 10:
            return JSONResponse({'error': 'Too many login attempts. Try again in 15 minutes.'}, status_code=429)
        bucket.count += 1
    org = db.scalar(select(Organization).where(Organization.slug == payload.organization.lower()).with_for_update())
    user = db.scalar(select(User).where(User.organization_id == org.id, User.email == payload.email.lower())) if org else None
    valid = verify_password(user.password_hash if user else DUMMY_HASH, payload.password)
    if not user or not valid or not user.active:
        if user:
            audit(db, user, 'auth.login_failed')
        return JSONResponse({'error': 'Invalid organization, email, or password.'}, status_code=401)
    for key in keys:
        bucket = db.get(LoginAttempt, key)
        bucket.count = max(0, bucket.count - 1)
    token, csrf = secrets.token_urlsafe(48), secrets.token_urlsafe(32)
    session = AuthSession(organization_id=org.id, user_id=user.id, token_hash=digest(token),
                          csrf_token=csrf, expires_at=now() + timedelta(hours=8), last_seen=now())
    db.add(session)
    audit(db, user, 'auth.login')
    response.set_cookie(COOKIE, token, httponly=True, secure=not LOCAL, samesite='strict', max_age=28800, path='/')
    return {'user': user_public(user), 'organization': public(org), 'csrf_token': csrf}


@router.get('/session')
def session(request: Request, user=Depends(current_user), db=Depends(get_db, scope='function')):
    return {'user': user_public(user), 'organization': public(db.get(Organization, user.organization_id)),
            'csrf_token': request.state.auth_session.csrf_token}


@router.post('/logout')
def logout(request: Request, response: Response, user=Depends(current_user), db=Depends(get_db, scope='function')):
    db.delete(request.state.auth_session)
    audit(db, user, 'auth.logout')
    response.delete_cookie(COOKIE, path='/')
    return {'success': True}


@router.post('/password')
def change_password(payload: PasswordIn, request: Request, user=Depends(current_user), db=Depends(get_db, scope='function')):
    if not verify_password(user.password_hash, payload.current_password):
        raise HTTPException(400, 'Current password is incorrect.')
    if payload.current_password == payload.new_password:
        raise HTTPException(400, 'Choose a different password.')
    user.password_hash = hasher.hash(payload.new_password)
    user.must_change_password = False
    db.execute(delete(AuthSession).where(AuthSession.user_id == user.id, AuthSession.id != request.state.auth_session.id))
    audit(db, user, 'auth.password_changed')
    return {'success': True}
