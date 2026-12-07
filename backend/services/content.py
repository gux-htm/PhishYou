"""Versioned content review. Approved records are never edited in place."""
from fastapi import HTTPException
from sqlalchemy import func, select
from core.security import audit, lock_org, owned, public
from models import Policy, Scenario


def validate_policy(db, user, data):
    policy_id = data.get('policy_id')
    if policy_id:
        policy = owned(db, Policy, policy_id, user)
        if policy.status != 'approved':
            raise HTTPException(409, 'Link an approved policy version.')


def save_content(db, user, model, payload, object_id=None):
    lock_org(db, user)
    data = payload.model_dump(mode='json')
    if model is Scenario:
        validate_policy(db, user, data)
    if object_id:
        obj = owned(db, model, object_id, user)
        if obj.status != 'draft':
            raise HTTPException(409, 'Only drafts may be edited. Create a revision first.')
        if user.role != 'admin' and obj.author_id != user.id:
            raise HTTPException(403, 'Only the author or an administrator may edit this draft.')
        obj.author_id = user.id
        for key, value in data.items():
            setattr(obj, key, value)
    else:
        obj = model(organization_id=user.organization_id, author_id=user.id, **data)
        db.add(obj)
    db.flush()
    audit(db, user, f'{model.__tablename__}.saved', obj.id)
    return public(obj)


def transition(db, user, model, object_id, action):
    lock_org(db, user)
    obj = owned(db, model, object_id, user)
    if action in ('submit', 'archive') and user.role != 'admin' and obj.author_id != user.id:
        raise HTTPException(403, 'Only the author or an administrator may transition this content.')
    if action == 'approve':
        if user.role != 'admin' or user.id == obj.author_id:
            raise HTTPException(403, 'A different administrator must approve this content.')
        if obj.status != 'in_review':
            raise HTTPException(409, 'Submit the draft for review first.')
        if model is Scenario:
            validate_policy(db, user, public(obj))
        obj.status = 'approved'
    elif action == 'submit' and obj.status == 'draft':
        obj.status = 'in_review'
    elif action == 'archive' and obj.status == 'approved':
        obj.status = 'archived'
    elif action == 'revise' and obj.status in ('in_review', 'approved', 'archived'):
        data = public(obj, ('id', 'created_at', 'version', 'status', 'author_id'))
        version = db.scalar(select(func.max(model.version)).where(model.organization_id == user.organization_id, model.family_id == obj.family_id)) + 1
        obj = model(**data, version=version, status='draft', author_id=user.id)
        db.add(obj)
    else:
        raise HTTPException(409, 'Invalid content transition.')
    db.flush()
    audit(db, user, f'{model.__tablename__}.{action}', obj.id)
    return public(obj)
