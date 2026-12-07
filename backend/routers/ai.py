
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from core.database import get_db
from core.security import admin, audit, lock_org, writer, staff
from config import ConfigError, TenantConfig
from schemas import AIConfigIn, DraftIn
from services.ai_usage import call
from services.ai_service import ai_service
from models import Scenario

router = APIRouter(prefix='/api/v1/ai', tags=['Optional AI'])


class EmailRequest(BaseModel):
    scenario_id: str
    target_role: str
    suspicious: bool = True
    language: str = 'en'


@router.get('/status')
def status(user=Depends(writer), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    return TenantConfig(db, user.organization_id).public()


@router.put('/config')
def save(payload: AIConfigIn, user=Depends(admin), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    config = TenantConfig(db, user.organization_id)
    try:
        config.save(payload)
    except ConfigError as exc:
        raise HTTPException(400, str(exc))
    audit(db, user, 'ai.configuration_changed')
    return config.public()


@router.post('/test-connection')
async def test(user=Depends(admin), db=Depends(get_db, scope='function')):
    return await call(db, user)


@router.post('/draft')
async def draft(payload: DraftIn, user=Depends(writer), db=Depends(get_db, scope='function')):
    return await call(db, user, payload)


@router.post('/generate-email')
def generate_email(
    request: EmailRequest,
    user=Depends(staff),
    db=Depends(get_db, scope='function')
):
    '''Generate a realistic phishing email using AI.'''
    lock_org(db, user)
    
    scenario = db.query(Scenario).filter(Scenario.id == request.scenario_id).first()
    if not scenario:
        raise HTTPException(404, 'Scenario not found')
    
    email = ai_service.generate_phishing_email(
        scenario_title=scenario.title,
        target_role=request.target_role,
        suspicious=request.suspicious,
        language=request.language
    )
    
    return {
        'success': True,
        'email': email,
        'scenario_id': request.scenario_id
    }


@router.post('/test')
def test_ai_connection(user=Depends(admin), db=Depends(get_db, scope='function')):
    '''Test AI email generation.'''
    lock_org(db, user)
    
    email = ai_service.generate_phishing_email(
        scenario_title='Password Reset Required',
        target_role='Employee',
        suspicious=True
    )
    
    return {
        'success': True,
        'email': email,
        'message': 'AI is working!' if email.get('verified') else 'Demo mode (no API key)'
    }
