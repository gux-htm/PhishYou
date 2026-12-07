"""AI email generation endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from core.database import get_db
from core.security import staff, writer
from services.ai_service import ai_service
from sqlalchemy.orm import Session
from models import Campaign, Scenario, User
from datetime import datetime

router = APIRouter(prefix='/api/v1/ai', tags=['AI'])


class EmailRequest(BaseModel):
    scenario_id: str
    target_role: str
    suspicious: bool = True
    language: str = "en"


class AnalysisRequest(BaseModel):
    user_action: str
    scenario_id: str


@router.post('/generate-email')
def generate_email(
    request: EmailRequest,
    user=Depends(staff),
    db: Session = Depends(get_db)
):
    """Generate a realistic phishing email using AI."""
    
    # Get scenario
    scenario = db.query(Scenario).filter(Scenario.id == request.scenario_id).first()
    if not scenario:
        raise HTTPException(404, "Scenario not found")
    
    # Generate email
    email = ai_service.generate_phishing_email(
        scenario_title=scenario.title,
        target_role=request.target_role,
        suspicious=request.suspicious,
        language=request.language
    )
    
    return {
        "success": True,
        "email": email,
        "scenario_id": request.scenario_id,
        "model": email.get("model_used", "unknown")
    }


@router.post('/analyze-response')
def analyze_response(
    request: AnalysisRequest,
    user=Depends(staff),
    db: Session = Depends(get_db)
):
    """Analyze user's phishing response and provide AI feedback."""
    
    scenario = db.query(Scenario).filter(Scenario.id == request.scenario_id).first()
    if not scenario:
        raise HTTPException(404, "Scenario not found")
    
    result = ai_service.analyze_response(
        user_action=request.user_action,
        scenario={
            "title": scenario.title,
            "suspicious": scenario.suspicious,
            "objective": scenario.objective
        }
    )
    
    return {
        "success": True,
        "analysis": result,
        "scenario_id": request.scenario_id
    }


@router.get('/health')
def health_check(user=Depends(staff)):
    """Check AI service health."""
    return {
        "status": "healthy" if ai_service.client else "using_demo_mode",
        "model": getattr(ai_service, 'model', 'gpt-4'),
        "service": "ai_generator"
    }


@router.post('/test')
def test_ai_connection(user=Depends(staff)):
    """Test AI connection and generation."""
    result = ai_service.generate_phishing_email(
        scenario_title="Password Reset Required",
        target_role="Employee",
        suspicious=True
    )
    
    return {
        "success": True,
        "email": result,
        "message": "AI is working correctly!" if result.get("verified") else "Using demo mode (no API key)"
    }
