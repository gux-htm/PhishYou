# PhishYou Backend Implementation Plan
## From Minimal Routers to Production-Ready API

**Current State:** Your backend has router files but minimal implementation  
**Goal:** Full-featured enterprise backend in 8-12 weeks  
**Approach:** Incremental, testable, production-ready

---

## 🎯 IMPLEMENTATION PRIORITY MATRIX

### P0 (Must Have - Week 1-4)
- ✅ Database models (all 13 tables)
- ✅ Authentication system (JWT + session management)
- ✅ Campaign CRUD operations
- ✅ Basic LLM integration (OpenAI or Qwen)
- ✅ Email delivery (SendGrid)

### P1 (Should Have - Week 5-8)
- ✅ Multi-platform delivery (WhatsApp, SMS)
- ✅ Behavioral analysis engine
- ✅ Real-time WebSocket updates
- ✅ Basic AAR generation
- ✅ Audit logging

### P2 (Nice to Have - Week 9-12)
- ✅ Voice synthesis integration
- ✅ Advanced analytics
- ✅ Threat intelligence mining
- ✅ API rate limiting
- ✅ Caching layer

---

## 📁 DETAILED FILE STRUCTURE

```
backend/
├── main.py                      # ✅ EXISTS - FastAPI app initialization
├── config.py                    # ✅ EXISTS - Configuration management
├── manage.py                    # ✅ EXISTS - CLI commands
│
├── core/                        # Core infrastructure
│   ├── __init__.py
│   ├── database.py             # ✅ EXISTS - DB connection
│   ├── security.py             # ✅ EXISTS - Auth utilities
│   ├── http.py                 # ✅ EXISTS - Middleware
│   ├── monitoring.py           # ✅ EXISTS - Health checks
│   ├── exceptions.py           # ⚠️ ADD - Custom exceptions
│   ├── dependencies.py         # ⚠️ ADD - FastAPI dependencies
│   └── websockets.py           # ⚠️ ADD - WebSocket manager
│
├── models/                      # Database models (ORM)
│   ├── __init__.py             # ✅ EXISTS
│   ├── organization.py         # ⚠️ ADD
│   ├── user.py                 # ⚠️ ADD
│   ├── campaign.py             # ⚠️ ADD
│   ├── target.py               # ⚠️ ADD
│   ├── persona.py              # ⚠️ ADD
│   ├── message.py              # ⚠️ ADD
│   ├── interaction.py          # ⚠️ ADD
│   ├── analytics.py            # ⚠️ ADD
│   ├── aar.py                  # ⚠️ ADD
│   ├── consent.py              # ⚠️ ADD
│   ├── audit.py                # ⚠️ ADD
│   └── threat_intelligence.py  # ⚠️ ADD
│
├── schemas/                     # Pydantic schemas (API contracts)
│   ├── __init__.py
│   ├── organization.py         # ⚠️ ADD
│   ├── user.py                 # ⚠️ ADD
│   ├── campaign.py             # ⚠️ ADD
│   ├── target.py               # ⚠️ ADD
│   ├── persona.py              # ⚠️ ADD
│   ├── message.py              # ⚠️ ADD
│   ├── analytics.py            # ⚠️ ADD
│   └── common.py               # ⚠️ ADD - Shared schemas
│
├── routers/                     # API endpoints
│   ├── auth.py                 # ✅ EXISTS - needs implementation
│   ├── organizations.py        # ✅ EXISTS - needs implementation
│   ├── campaigns.py            # ✅ EXISTS - needs implementation
│   ├── scenarios.py            # ✅ EXISTS - needs implementation
│   ├── learning.py             # ✅ EXISTS - needs implementation
│   ├── reports.py              # ✅ EXISTS - needs implementation
│   ├── audit.py                # ✅ EXISTS - needs implementation
│   ├── ai.py                   # ✅ EXISTS - needs implementation
│   ├── detector.py             # ✅ EXISTS - needs implementation
│   ├── usage.py                # ✅ EXISTS - needs implementation
│   └── policies.py             # ✅ EXISTS - needs implementation
│
├── services/                    # Business logic layer
│   ├── __init__.py
│   ├── llm_service.py          # ⚠️ ADD - LLM integration
│   ├── conversation_engine.py  # ⚠️ ADD - AI agent logic
│   ├── persona_service.py      # ⚠️ ADD - Persona management
│   ├── trigger_engine.py       # ⚠️ ADD - Psychological triggers
│   ├── email_service.py        # ⚠️ ADD - Email delivery
│   ├── whatsapp_service.py     # ⚠️ ADD - WhatsApp delivery
│   ├── sms_service.py          # ⚠️ ADD - SMS delivery
│   ├── voice_service.py        # ⚠️ ADD - Voice call delivery
│   ├── campaign_orchestrator.py # ⚠️ ADD - Campaign management
│   ├── behavioral_analysis.py  # ⚠️ ADD - Emoji, timing, sentiment
│   ├── aar_engine.py           # ⚠️ ADD - Report generation
│   ├── threat_intelligence.py  # ⚠️ ADD - Pattern mining
│   ├── consent_service.py      # ⚠️ ADD - Consent management
│   └── audit_service.py        # ⚠️ ADD - Audit logging
│
├── utils/                       # Helper utilities
│   ├── __init__.py
│   ├── crypto.py               # ⚠️ ADD - Encryption utilities
│   ├── validators.py           # ⚠️ ADD - Input validation
│   ├── parsers.py              # ⚠️ ADD - Data parsing
│   └── formatters.py           # ⚠️ ADD - Output formatting
│
├── migrations/                  # Alembic migrations
│   └── versions/               # Migration files
│
├── tests/                       # Test suite
│   ├── test_api/               # API endpoint tests
│   ├── test_services/          # Service layer tests
│   ├── test_models/            # Model tests
│   └── conftest.py             # Pytest fixtures
│
└── detector/                    # ML model for phishing detection
    ├── train.py                # Training script
    └── model.py                # Model definition
```

---

## 📝 WEEK-BY-WEEK IMPLEMENTATION PLAN

### **WEEK 1: Foundation & Database**

#### Day 1-2: Database Models
**File:** `backend/models/organization.py`
```python
from sqlalchemy import Column, String, Boolean, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from core.database import Base
import uuid
from datetime import datetime

class Organization(Base):
    __tablename__ = 'organizations'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, nullable=False)
    is_fictional = Column(Boolean, default=False)
    
    # Settings
    settings = Column(JSON, default={})
    compliance_config = Column(JSON, default={})
    retention_days = Column(Integer, default=180)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    users = relationship("User", back_populates="organization", cascade="all, delete-orphan")
    campaigns = relationship("Campaign", back_populates="organization", cascade="all, delete-orphan")
    targets = relationship("Target", back_populates="organization", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Organization {self.name}>"
```

**File:** `backend/models/user.py`
```python
from sqlalchemy import Column, String, Enum, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from core.database import Base
import enum

class UserRole(enum.Enum):
    CISO = "ciso"
    SECURITY_MANAGER = "security_manager"
    TRAINER = "trainer"
    AUDITOR = "auditor"
    EMPLOYEE = "employee"

class User(Base):
    __tablename__ = 'users'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey('organizations.id'), nullable=False)
    
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)
    is_temporary_password = Column(Boolean, default=False)
    last_login = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    organization = relationship("Organization", back_populates="users")
    created_campaigns = relationship("Campaign", back_populates="creator")
    
    def has_permission(self, permission: str) -> bool:
        permissions = {
            UserRole.CISO: ['all'],
            UserRole.SECURITY_MANAGER: ['view_campaigns', 'create_campaigns', 'view_reports'],
            UserRole.TRAINER: ['create_campaigns', 'view_reports'],
            UserRole.AUDITOR: ['view_reports', 'view_audit_logs'],
            UserRole.EMPLOYEE: ['view_own_results']
        }
        return 'all' in permissions.get(self.role, []) or permission in permissions.get(self.role, [])
```

**File:** `backend/models/campaign.py`
```python
from sqlalchemy import Column, String, Enum, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from core.database import Base
import enum

class CampaignStatus(enum.Enum):
    CREATED = "created"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    HALTED = "halted"

class PersistenceTier(enum.Enum):
    A = "A"  # Aggressive
    B = "B"  # Balanced
    C = "C"  # Cautious

class Campaign(Base):
    __tablename__ = 'campaigns'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey('organizations.id'), nullable=False)
    creator_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    
    name = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(Enum(CampaignStatus), default=CampaignStatus.CREATED, nullable=False)
    tier = Column(Enum(PersistenceTier), default=PersistenceTier.B)
    
    # Configuration
    personas = Column(JSON, default=[])  # List of persona IDs
    trigger_config = Column(JSON, default={})  # Psychological triggers
    platform_config = Column(JSON, default={})  # Email, WhatsApp, SMS, Voice
    
    # Scheduling
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    due_date = Column(DateTime)
    
    # Consent & Authorization
    authorization_documented = Column(Boolean, default=False)
    authorization_notes = Column(Text)
    
    # Metrics
    target_count = Column(Integer, default=0)
    compromised_count = Column(Integer, default=0)
    defended_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    organization = relationship("Organization", back_populates="campaigns")
    creator = relationship("User", back_populates="created_campaigns")
    targets = relationship("CampaignTarget", back_populates="campaign")
    messages = relationship("Message", back_populates="campaign")
    analytics = relationship("CampaignAnalytics", back_populates="campaign", uselist=False)
```

**File:** `backend/models/target.py`
```python
from sqlalchemy import Column, String, Integer, ForeignKey, JSON, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

class Target(Base):
    __tablename__ = 'targets'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey('organizations.id'), nullable=False)
    
    email = Column(String(255), nullable=False)
    phone = Column(String(50))
    full_name = Column(String(255))
    department = Column(String(100))
    role = Column(String(100))
    
    # Consent
    consent_given = Column(Boolean, default=False)
    consent_date = Column(DateTime)
    consent_withdrawn = Column(Boolean, default=False)
    
    # Profile
    psychological_profile = Column(JSON, default={})
    vulnerability_score = Column(Float, default=0.5)
    
    # Relationships
    organization = relationship("Organization", back_populates="targets")
    campaign_assignments = relationship("CampaignTarget", back_populates="target")

class CampaignTarget(Base):
    __tablename__ = 'campaign_targets'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id = Column(UUID(as_uuid=True), ForeignKey('campaigns.id'), nullable=False)
    target_id = Column(UUID(as_uuid=True), ForeignKey('targets.id'), nullable=False)
    
    status = Column(String(50), default='pending')  # pending, engaged, compromised, defended, blocked
    resistance_score = Column(Float, default=0.0)
    
    # Metrics
    messages_sent = Column(Integer, default=0)
    messages_received = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    time_to_compromise = Column(Integer)  # seconds
    
    # Relationships
    campaign = relationship("Campaign", back_populates="targets")
    target = relationship("Target", back_populates="campaign_assignments")
```

**File:** `backend/models/message.py`
```python
from sqlalchemy import Column, String, Text, Enum, ForeignKey, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
import enum

class MessagePlatform(enum.Enum):
    EMAIL = "email"
    WHATSAPP = "whatsapp"
    SMS = "sms"
    VOICE = "voice"
    LINKEDIN = "linkedin"
    INSTAGRAM = "instagram"

class MessageDirection(enum.Enum):
    OUTBOUND = "outbound"  # AI to target
    INBOUND = "inbound"    # Target to AI

class Message(Base):
    __tablename__ = 'messages'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id = Column(UUID(as_uuid=True), ForeignKey('campaigns.id'), nullable=False)
    target_id = Column(UUID(as_uuid=True), ForeignKey('targets.id'), nullable=False)
    
    platform = Column(Enum(MessagePlatform), nullable=False)
    direction = Column(Enum(MessageDirection), nullable=False)
    
    subject = Column(String(500))  # For email
    content = Column(Text, nullable=False)
    metadata = Column(JSON, default={})  # Platform-specific data
    
    # AI Context
    persona_used = Column(String(100))
    triggers_used = Column(JSON, default=[])
    
    # Tracking
    delivered = Column(Boolean, default=False)
    read = Column(Boolean, default=False)
    clicked = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    campaign = relationship("Campaign", back_populates="messages")
```

**File:** `backend/models/persona.py`
```python
from sqlalchemy import Column, String, Text, JSON, Boolean

class Persona(Base):
    __tablename__ = 'personas'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    name = Column(String(100), nullable=False)
    role = Column(String(100))  # CEO, IT Support, HR, Finance
    description = Column(Text)
    
    # AI Configuration
    system_prompt = Column(Text, nullable=False)
    tone = Column(String(50))  # formal, casual, urgent, friendly
    language = Column(String(10), default='en')  # en, ur, ur-roman
    
    # Behavioral Traits
    urgency_level = Column(Float, default=0.5)  # 0.0 - 1.0
    authority_level = Column(Float, default=0.5)
    persistence_level = Column(Float, default=0.5)
    
    # Configuration
    preferred_triggers = Column(JSON, default=[])
    communication_style = Column(JSON, default={})
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
```

**Tasks:**
- [ ] Create all 13 model files
- [ ] Add relationships between models
- [ ] Create Alembic migration
- [ ] Test database creation

#### Day 3-4: Pydantic Schemas
**File:** `backend/schemas/campaign.py`
```python
from pydantic import BaseModel, Field, UUID4
from typing import Optional, List
from datetime import datetime
from enum import Enum

class CampaignStatus(str, Enum):
    CREATED = "created"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    HALTED = "halted"

class PersistenceTier(str, Enum):
    A = "A"
    B = "B"
    C = "C"

class CampaignCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=255)
    description: Optional[str] = None
    tier: PersistenceTier = PersistenceTier.B
    personas: List[UUID4] = []
    trigger_config: dict = {}
    target_ids: List[UUID4]
    due_date: datetime
    authorization_documented: bool = False
    authorization_notes: Optional[str] = None

class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[CampaignStatus] = None
    due_date: Optional[datetime] = None

class CampaignResponse(BaseModel):
    id: UUID4
    name: str
    description: Optional[str]
    status: CampaignStatus
    tier: PersistenceTier
    target_count: int
    compromised_count: int
    defended_count: int
    created_at: datetime
    start_date: Optional[datetime]
    
    class Config:
        from_attributes = True

class CampaignDetail(CampaignResponse):
    personas: List[dict]
    trigger_config: dict
    targets: List[dict]
    recent_messages: List[dict]
```

**Tasks:**
- [ ] Create schemas for all models
- [ ] Add validation rules
- [ ] Add documentation strings

#### Day 5: Authentication System
**File:** `backend/services/auth_service.py`
```python
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
import secrets

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = "your-secret-key"  # Move to env
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class AuthService:
    @staticmethod
    def hash_password(password: str) -> str:
        return pwd_context.hash(password)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str) -> Optional[dict]:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return payload
        except JWTError:
            return None
    
    @staticmethod
    def generate_temporary_password() -> str:
        return secrets.token_urlsafe(12)
```

**File:** `backend/routers/auth.py` (UPDATE)
```python
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from core.database import get_db
from services.auth_service import AuthService
from models.user import User
from schemas.auth import Token, UserLogin, UserResponse

router = APIRouter(prefix="/api/auth", tags=["authentication"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not AuthService.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled"
        )
    
    access_token = AuthService.create_access_token(
        data={"sub": str(user.id), "org_id": str(user.organization_id), "role": user.role.value}
    )
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "requires_password_change": user.is_temporary_password
    }

@router.get("/me", response_model=UserResponse)
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    payload = AuthService.verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.query(User).filter(User.id == payload["sub"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user

@router.post("/change-password")
async def change_password(
    old_password: str,
    new_password: str,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    user = await get_current_user(token, db)
    
    if not AuthService.verify_password(old_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect old password")
    
    user.password_hash = AuthService.hash_password(new_password)
    user.is_temporary_password = False
    db.commit()
    
    return {"message": "Password changed successfully"}
```

---

### **WEEK 2: Campaign Management & LLM Integration**

#### Day 1-2: Campaign CRUD Operations
**File:** `backend/routers/campaigns.py` (UPDATE)
```python
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from core.database import get_db
from models.campaign import Campaign, CampaignTarget
from models.target import Target
from schemas.campaign import CampaignCreate, CampaignUpdate, CampaignResponse, CampaignDetail
from routers.auth import get_current_user

router = APIRouter(prefix="/api/campaigns", tags=["campaigns"])

@router.post("/", response_model=CampaignResponse, status_code=201)
async def create_campaign(
    campaign_data: CampaignCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    # Validate targets belong to organization
    targets = db.query(Target).filter(
        Target.id.in_(campaign_data.target_ids),
        Target.organization_id == current_user.organization_id
    ).all()
    
    if len(targets) != len(campaign_data.target_ids):
        raise HTTPException(status_code=400, detail="Invalid target IDs")
    
    # Create campaign
    campaign = Campaign(
        organization_id=current_user.organization_id,
        creator_id=current_user.id,
        name=campaign_data.name,
        description=campaign_data.description,
        tier=campaign_data.tier,
        personas=campaign_data.personas,
        trigger_config=campaign_data.trigger_config,
        due_date=campaign_data.due_date,
        authorization_documented=campaign_data.authorization_documented,
        authorization_notes=campaign_data.authorization_notes,
        target_count=len(targets)
    )
    
    db.add(campaign)
    db.flush()
    
    # Assign targets
    for target in targets:
        campaign_target = CampaignTarget(
            campaign_id=campaign.id,
            target_id=target.id
        )
        db.add(campaign_target)
    
    db.commit()
    db.refresh(campaign)
    
    return campaign

@router.get("/", response_model=List[CampaignResponse])
async def list_campaigns(
    status: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    query = db.query(Campaign).filter(Campaign.organization_id == current_user.organization_id)
    
    if status:
        query = query.filter(Campaign.status == status)
    
    campaigns = query.offset(skip).limit(limit).all()
    return campaigns

@router.get("/{campaign_id}", response_model=CampaignDetail)
async def get_campaign(
    campaign_id: UUID4,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.organization_id == current_user.organization_id
    ).first()
    
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    return campaign

@router.post("/{campaign_id}/start")
async def start_campaign(
    campaign_id: UUID4,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.organization_id == current_user.organization_id
    ).first()
    
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    if campaign.status != "created":
        raise HTTPException(status_code=400, detail="Campaign already started")
    
    if not campaign.authorization_documented:
        raise HTTPException(status_code=400, detail="Authorization not documented")
    
    campaign.status = "active"
    campaign.start_date = datetime.utcnow()
    db.commit()
    
    # Trigger campaign orchestrator (async task)
    from services.campaign_orchestrator import CampaignOrchestrator
    orchestrator = CampaignOrchestrator(db)
    await orchestrator.start_campaign(campaign_id)
    
    return {"message": "Campaign started", "campaign_id": campaign_id}

@router.post("/{campaign_id}/halt")
async def halt_campaign(
    campaign_id: UUID4,
    reason: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.organization_id == current_user.organization_id
    ).first()
    
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    campaign.status = "halted"
    db.commit()
    
    # Log halt reason
    from services.audit_service import AuditService
    await AuditService.log_event(
        db, "campaign_halted", current_user.id, campaign_id, {"reason": reason}
    )
    
    return {"message": "Campaign halted"}
```

#### Day 3-5: LLM Integration
**File:** `backend/services/llm_service.py`
```python
from openai import AsyncOpenAI
from typing import List, Dict
import os

class LLMService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
    
    async def generate_response(
        self,
        conversation_history: List[Dict[str, str]],
        persona_prompt: str,
        trigger_config: dict,
        target_profile: dict
    ) -> str:
        """
        Generate AI response based on conversation context
        """
        # Build system prompt
        system_prompt = self._build_system_prompt(persona_prompt, trigger_config, target_profile)
        
        # Prepare messages
        messages = [
            {"role": "system", "content": system_prompt}
        ] + conversation_history
        
        # Call LLM
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )
        
        return response.choices[0].message.content
    
    def _build_system_prompt(self, persona_prompt: str, trigger_config: dict, target_profile: dict) -> str:
        """
        Construct comprehensive system prompt
        """
        triggers = ', '.join(trigger_config.get('active_triggers', []))
        
        prompt = f"""
{persona_prompt}

PSYCHOLOGICAL TRIGGERS TO USE:
{triggers}

TARGET PROFILE:
- Department: {target_profile.get('department', 'Unknown')}
- Role: {target_profile.get('role', 'Unknown')}
- Vulnerability Score: {target_profile.get('vulnerability_score', 0.5)}

INSTRUCTIONS:
1. Stay in character as the persona
2. Use the specified psychological triggers naturally
3. Adapt based on target responses
4. Be persuasive but realistic
5. If target shows strong resistance, back off gracefully
6. Maximum 150 words per response

IMPORTANT: You are conducting authorized security training. Do NOT:
- Request actual credentials or sensitive data
- Cause distress beyond training objectives
- Continue if target explicitly withdraws consent
"""
        return prompt
```

**File:** `backend/services/conversation_engine.py`
```python
from typing import Dict, List
from sqlalchemy.orm import Session
from models.message import Message, MessageDirection
from models.persona import Persona
from models.target import Target
from services.llm_service import LLMService
from services.behavioral_analysis import BehavioralAnalyzer
import enum

class ConversationState(enum.Enum):
    INITIAL = "initial"
    ENGAGED = "engaged"
    RESISTANT = "resistant"
    SUSPICIOUS = "suspicious"
    COMPROMISED = "compromised"
    DEFENDED = "defended"

class ConversationEngine:
    def __init__(self, db: Session, campaign_id: str, target_id: str):
        self.db = db
        self.campaign_id = campaign_id
        self.target_id = target_id
        self.llm_service = LLMService()
        self.analyzer = BehavioralAnalyzer()
        self.state = ConversationState.INITIAL
    
    async def process_message(self, user_message: str) -> Dict:
        """
        Process incoming message from target and generate response
        """
        # Save incoming message
        incoming_msg = Message(
            campaign_id=self.campaign_id,
            target_id=self.target_id,
            platform="email",  # or detect from context
            direction=MessageDirection.INBOUND,
            content=user_message
        )
        self.db.add(incoming_msg)
        self.db.commit()
        
        # Analyze message for resistance signals
        analysis = await self.analyzer.analyze_message(user_message)
        
        # Update conversation state
        self._update_state(analysis)
        
        # Get conversation history
        history = self._get_conversation_history()
        
        # Get persona and config
        campaign = self.db.query(Campaign).filter(Campaign.id == self.campaign_id).first()
        persona = self.db.query(Persona).filter(Persona.id == campaign.personas[0]).first()
        target = self.db.query(Target).filter(Target.id == self.target_id).first()
        
        # Generate AI response
        ai_response = await self.llm_service.generate_response(
            conversation_history=history,
            persona_prompt=persona.system_prompt,
            trigger_config=campaign.trigger_config,
            target_profile={
                "department": target.department,
                "role": target.role,
                "vulnerability_score": target.vulnerability_score
            }
        )
        
        # Save AI response
        outgoing_msg = Message(
            campaign_id=self.campaign_id,
            target_id=self.target_id,
            platform="email",
            direction=MessageDirection.OUTBOUND,
            content=ai_response,
            persona_used=persona.name,
            triggers_used=campaign.trigger_config.get('active_triggers', [])
        )
        self.db.add(outgoing_msg)
        self.db.commit()
        
        return {
            "response": ai_response,
            "state": self.state.value,
            "analysis": analysis
        }
    
    def _get_conversation_history(self) -> List[Dict[str, str]]:
        """
        Get conversation history for context
        """
        messages = self.db.query(Message).filter(
            Message.campaign_id == self.campaign_id,
            Message.target_id == self.target_id
        ).order_by(Message.created_at).all()
        
        history = []
        for msg in messages:
            role = "assistant" if msg.direction == MessageDirection.OUTBOUND else "user"
            history.append({"role": role, "content": msg.content})
        
        return history
    
    def _update_state(self, analysis: Dict):
        """
        Update conversation state based on analysis
        """
        resistance_score = analysis.get('resistance_score', 0.0)
        
        if resistance_score > 0.7:
            self.state = ConversationState.RESISTANT
        elif resistance_score > 0.5:
            self.state = ConversationState.SUSPICIOUS
        elif 'verification' in analysis.get('keywords', []):
            self.state = ConversationState.DEFENDED
        else:
            self.state = ConversationState.ENGAGED
```

---

### **WEEK 3: Multi-Platform Delivery**

#### Email Service
**File:** `backend/services/email_service.py`
```python
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, TrackingSettings, ClickTracking
import os

class EmailService:
    def __init__(self):
        self.client = SendGridAPIClient(os.getenv("SENDGRID_API_KEY"))
    
    async def send_phishing_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        sender_name: str,
        sender_email: str,
        tracking_url: str
    ):
        """
        Send phishing simulation email with tracking
        """
        # Add tracking pixel and links
        tracked_body = self._add_tracking(body, tracking_url)
        
        message = Mail(
            from_email=(sender_email, sender_name),
            to_emails=to_email,
            subject=subject,
            html_content=tracked_body
        )
        
        # Enable click tracking
        message.tracking_settings = TrackingSettings()
        message.tracking_settings.click_tracking = ClickTracking(enable=True, enable_text=False)
        
        # Send
        response = self.client.send(message)
        
        return {
            "status": "sent",
            "message_id": response.headers.get('X-Message-Id'),
            "status_code": response.status_code
        }
    
    def _add_tracking(self, body: str, tracking_url: str) -> str:
        """
        Add tracking pixel and convert links to tracked links
        """
        # Add invisible tracking pixel
        tracking_pixel = f'<img src="{tracking_url}/pixel" width="1" height="1" />'
        
        # Convert links to tracking URLs
        # (simplified - real implementation would parse HTML and replace links)
        
        return body + tracking_pixel
```

#### WhatsApp Service
**File:** `backend/services/whatsapp_service.py`
```python
from twilio.rest import Client
import os

class WhatsAppService:
    def __init__(self):
        self.client = Client(
            os.getenv("TWILIO_ACCOUNT_SID"),
            os.getenv("TWILIO_AUTH_TOKEN")
        )
        self.from_number = os.getenv("TWILIO_WHATSAPP_NUMBER")
    
    async def send_message(
        self,
        to_phone: str,
        message: str,
        media_url: str = None
    ):
        """
        Send WhatsApp message via Twilio
        """
        # Format phone number
        to_whatsapp = f"whatsapp:{to_phone}"
        from_whatsapp = f"whatsapp:{self.from_number}"
        
        try:
            message = self.client.messages.create(
                from_=from_whatsapp,
                to=to_whatsapp,
                body=message,
                media_url=[media_url] if media_url else None
            )
            
            return {
                "status": "sent",
                "sid": message.sid,
                "to": to_phone
            }
        except Exception as e:
            return {
                "status": "failed",
                "error": str(e)
            }
    
    async def handle_incoming(self, webhook_data: dict):
        """
        Handle incoming WhatsApp message webhook
        """
        from_number = webhook_data.get('From', '').replace('whatsapp:', '')
        body = webhook_data.get('Body', '')
        
        # Find target by phone number
        # Process message through conversation engine
        # Return response
        
        return {"status": "processed"}
```

---

### **WEEK 4: Behavioral Analysis & AAR**

#### Behavioral Analysis
**File:** `backend/services/behavioral_analysis.py`
```python
from typing import Dict, List
import re
from textblob import TextBlob

class BehavioralAnalyzer:
    # Emoji sentiment mapping
    EMOJI_SENTIMENT = {
        '😊': 0.8, '😂': 0.9, '👍': 0.7, '✅': 0.8,  # Positive
        '😐': 0.0, '🤔': -0.2, '🤨': -0.3,          # Neutral/Skeptical
        '😡': -0.9, '😰': -0.7, '⚠️': -0.6, '🚫': -0.8  # Negative/Resistant
    }
    
    async def analyze_message(self, text: str) -> Dict:
        """
        Comprehensive message analysis
        """
        return {
            "emoji_score": self._analyze_emojis(text),
            "sentiment_score": self._analyze_sentiment(text),
            "resistance_signals": self._detect_resistance(text),
            "keywords": self._extract_keywords(text),
            "resistance_score": self._calculate_resistance_score(text)
        }
    
    def _analyze_emojis(self, text: str) -> float:
        """
        Extract and score emojis
        """
        # Extract all emojis
        emoji_pattern = re.compile("["
            u"\U0001F600-\U0001F64F"  # emoticons
            u"\U0001F300-\U0001F5FF"  # symbols & pictographs
            u"\U0001F680-\U0001F6FF"  # transport & map
            u"\U0001F1E0-\U0001F1FF"  # flags
            "]+", flags=re.UNICODE)
        
        emojis = emoji_pattern.findall(text)
        if not emojis:
            return 0.0
        
        scores = [self.EMOJI_SENTIMENT.get(e, 0.0) for e in emojis]
        return sum(scores) / len(scores)
    
    def _analyze_sentiment(self, text: str) -> float:
        """
        Sentiment analysis using TextBlob
        """
        blob = TextBlob(text)
        return blob.sentiment.polarity  # Returns -1 to 1
    
    def _detect_resistance(self, text: str) -> List[str]:
        """
        Detect resistance signals
        """
        resistance_keywords = [
            'verify', 'suspicious', 'fake', 'scam', 'phishing',
            'not sure', 'doubt', 'concerned', 'report', 'IT',
            'security', 'confirm', 'call you back'
        ]
        
        text_lower = text.lower()
        detected = [kw for kw in resistance_keywords if kw in text_lower]
        
        return detected
    
    def _extract_keywords(self, text: str) -> List[str]:
        """
        Extract important keywords
        """
        # Simple keyword extraction (can be enhanced with NLP)
        words = re.findall(r'\b\w+\b', text.lower())
        # Filter stopwords and return unique
        stopwords = set(['the', 'a', 'an', 'and', 'or', 'but', 'is', 'are', 'was', 'were'])
        keywords = [w for w in words if w not in stopwords and len(w) > 3]
        return list(set(keywords))
    
    def _calculate_resistance_score(self, text: str) -> float:
        """
        Calculate overall resistance score (0.0 - 1.0)
        0.0 = easily manipulated, 1.0 = highly resistant
        """
        emoji_score = self._analyze_emojis(text)
        sentiment_score = self._analyze_sentiment(text)
        resistance_signals = len(self._detect_resistance(text))
        
        # Weighted calculation
        score = 0.0
        
        # Negative emojis increase resistance
        if emoji_score < 0:
            score += abs(emoji_score) * 0.3
        
        # Negative sentiment increases resistance
        if sentiment_score < 0:
            score += abs(sentiment_score) * 0.3
        
        # Each resistance signal adds 0.1 (capped at 0.4)
        score += min(resistance_signals * 0.1, 0.4)
        
        return min(score, 1.0)

class TimingAnalyzer:
    async def analyze_response_time(self, messages: List) -> Dict:
        """
        Analyze response timing patterns
        """
        if len(messages) < 2:
            return {"avg_response_time": 0, "pattern": "insufficient_data"}
        
        response_times = []
        for i in range(1, len(messages)):
            if messages[i].direction == "inbound":
                delta = (messages[i].created_at - messages[i-1].created_at).total_seconds()
                response_times.append(delta)
        
        if not response_times:
            return {"avg_response_time": 0, "pattern": "no_responses"}
        
        avg_time = sum(response_times) / len(response_times)
        
        # Classify pattern
        if avg_time < 30:
            pattern = "impulsive"  # High vulnerability
        elif avg_time < 300:
            pattern = "normal"
        else:
            pattern = "cautious"  # Higher resistance
        
        return {
            "avg_response_time": avg_time,
            "pattern": pattern,
            "response_count": len(response_times)
        }
```

#### AAR Generation
**File:** `backend/services/aar_engine.py`
```python
from typing import Dict
from sqlalchemy.orm import Session
from models.campaign import Campaign
from models.message import Message
from models.target import CampaignTarget
from services.behavioral_analysis import BehavioralAnalyzer, TimingAnalyzer
import statistics

class AAREngine:
    def __init__(self, db: Session):
        self.db = db
        self.behavioral_analyzer = BehavioralAnalyzer()
        self.timing_analyzer = TimingAnalyzer()
    
    async def generate_aar(self, campaign_id: str) -> Dict:
        """
        Generate comprehensive After-Action Report
        """
        campaign = self.db.query(Campaign).filter(Campaign.id == campaign_id).first()
        
        if not campaign:
            raise ValueError("Campaign not found")
        
        # 1. Executive Summary
        executive_summary = await self._generate_executive_summary(campaign)
        
        # 2. Behavioral Timeline
        behavioral_timeline = await self._generate_behavioral_timeline(campaign_id)
        
        # 3. Trigger Effectiveness
        trigger_effectiveness = await self._analyze_trigger_effectiveness(campaign_id)
        
        # 4. Time-to-Compromise
        ttc_curve = await self._generate_ttc_curve(campaign_id)
        
        # 5. Policy Gaps
        policy_gaps = await self._identify_policy_gaps(campaign)
        
        # 6. Comparative Performance
        comparative_perf = await self._compare_performance(campaign)
        
        # 7. Coaching Recommendations
        coaching = await self._generate_coaching(campaign)
        
        return {
            "campaign_id": campaign_id,
            "campaign_name": campaign.name,
            "generated_at": datetime.utcnow(),
            "sections": {
                "executive_summary": executive_summary,
                "behavioral_timeline": behavioral_timeline,
                "trigger_effectiveness": trigger_effectiveness,
                "time_to_compromise": ttc_curve,
                "policy_gaps": policy_gaps,
                "comparative_performance": comparative_perf,
                "coaching_recommendations": coaching
            }
        }
    
    async def _generate_executive_summary(self, campaign: Campaign) -> Dict:
        """
        High-level campaign results
        """
        total_targets = campaign.target_count
        compromised = campaign.compromised_count
        defended = campaign.defended_count
        
        return {
            "total_targets": total_targets,
            "compromised": compromised,
            "defended": defended,
            "compromise_rate": compromised / total_targets if total_targets > 0 else 0,
            "defense_rate": defended / total_targets if total_targets > 0 else 0,
            "campaign_duration_days": (datetime.utcnow() - campaign.start_date).days if campaign.start_date else 0
        }
    
    async def _generate_behavioral_timeline(self, campaign_id: str) -> List[Dict]:
        """
        Timeline of key behavioral events
        """
        messages = self.db.query(Message).filter(
            Message.campaign_id == campaign_id
        ).order_by(Message.created_at).all()
        
        timeline = []
        for msg in messages:
            if msg.direction == "inbound":
                analysis = await self.behavioral_analyzer.analyze_message(msg.content)
                timeline.append({
                    "timestamp": msg.created_at,
                    "target_id": msg.target_id,
                    "resistance_score": analysis['resistance_score'],
                    "resistance_signals": analysis['resistance_signals'],
                    "sentiment": analysis['sentiment_score']
                })
        
        return timeline
    
    async def _analyze_trigger_effectiveness(self, campaign_id: str) -> Dict:
        """
        Which psychological triggers worked best
        """
        messages = self.db.query(Message).filter(
            Message.campaign_id == campaign_id,
            Message.direction == "outbound"
        ).all()
        
        trigger_stats = {}
        for msg in messages:
            for trigger in msg.triggers_used:
                if trigger not in trigger_stats:
                    trigger_stats[trigger] = {"sent": 0, "replied": 0}
                trigger_stats[trigger]["sent"] += 1
                
                # Check if target replied
                reply = self.db.query(Message).filter(
                    Message.campaign_id == campaign_id,
                    Message.target_id == msg.target_id,
                    Message.direction == "inbound",
                    Message.created_at > msg.created_at
                ).first()
                
                if reply:
                    trigger_stats[trigger]["replied"] += 1
        
        # Calculate effectiveness
        for trigger, stats in trigger_stats.items():
            stats["effectiveness"] = stats["replied"] / stats["sent"] if stats["sent"] > 0 else 0
        
        return trigger_stats
    
    async def _generate_ttc_curve(self, campaign_id: str) -> Dict:
        """
        Time-to-Compromise distribution
        """
        targets = self.db.query(CampaignTarget).filter(
            CampaignTarget.campaign_id == campaign_id,
            CampaignTarget.time_to_compromise.isnot(None)
        ).all()
        
        ttc_values = [t.time_to_compromise for t in targets]
        
        if not ttc_values:
            return {"error": "No compromises recorded"}
        
        return {
            "mean": statistics.mean(ttc_values),
            "median": statistics.median(ttc_values),
            "min": min(ttc_values),
            "max": max(ttc_values),
            "std_dev": statistics.stdev(ttc_values) if len(ttc_values) > 1 else 0,
            "distribution": ttc_values
        }
    
    async def _identify_policy_gaps(self, campaign: Campaign) -> List[str]:
        """
        Identify organizational policy weaknesses
        """
        gaps = []
        
        # Example gap detection logic
        if campaign.compromised_count > campaign.target_count * 0.5:
            gaps.append("High compromise rate suggests lack of verification training")
        
        # Check if any targets compromised via phone
        phone_compromises = self.db.query(Message).filter(
            Message.campaign_id == campaign.id,
            Message.platform.in_(["voice", "sms"]),
            Message.clicked == True
        ).count()
        
        if phone_compromises > 0:
            gaps.append("Phone-based attacks successful - need voice verification policy")
        
        return gaps
    
    async def _compare_performance(self, campaign: Campaign) -> Dict:
        """
        Compare against historical campaigns
        """
        # Get all completed campaigns in organization
        historical = self.db.query(Campaign).filter(
            Campaign.organization_id == campaign.organization_id,
            Campaign.status == "completed",
            Campaign.id != campaign.id
        ).all()
        
        if not historical:
            return {"error": "No historical data"}
        
        historical_rates = [c.compromised_count / c.target_count for c in historical if c.target_count > 0]
        current_rate = campaign.compromised_count / campaign.target_count if campaign.target_count > 0 else 0
        
        return {
            "current_compromise_rate": current_rate,
            "historical_avg": statistics.mean(historical_rates) if historical_rates else 0,
            "historical_campaigns": len(historical),
            "improvement": current_rate < statistics.mean(historical_rates) if historical_rates else None
        }
    
    async def _generate_coaching(self, campaign: Campaign) -> List[str]:
        """
        Personalized coaching recommendations
        """
        recommendations = []
        
        compromise_rate = campaign.compromised_count / campaign.target_count if campaign.target_count > 0 else 0
        
        if compromise_rate > 0.6:
            recommendations.append("Focus on verification procedures training")
            recommendations.append("Implement call-back verification policy")
        
        if compromise_rate > 0.4:
            recommendations.append("Conduct department-specific training")
        
        recommendations.append("Share AAR with all participants for learning")
        
        return recommendations
```

---

## 🚀 QUICK START COMMANDS

### Initialize Database
```bash
cd backend
python manage.py migrate
python manage.py seed-demo
```

### Run Development Server
```bash
# Backend
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Frontend (separate terminal)
cd frontend
npm run dev
```

### Run Tests
```bash
cd backend
pytest tests/ -v
```

### Docker Development
```bash
docker-compose up -d
docker-compose logs -f app
```

---

## 📚 ADDITIONAL RESOURCES

### Backend Libraries to Add
```txt
# requirements.txt additions
openai==1.5.0              # LLM integration
sendgrid==6.10.0           # Email delivery
twilio==8.10.0             # WhatsApp/SMS/Voice
textblob==0.17.1           # Sentiment analysis
python-jose[cryptography]  # JWT
passlib[bcrypt]            # Password hashing
redis==5.0.1               # Caching
celery==5.3.4              # Background tasks
```

### Testing Strategy
- Unit tests for each service
- Integration tests for API endpoints
- End-to-end tests with Playwright
- Load testing with Locust
- Security testing with OWASP ZAP

---

## ✅ IMPLEMENTATION CHECKLIST

### Week 1
- [ ] All 13 database models created
- [ ] Pydantic schemas for all models
- [ ] Authentication system working
- [ ] Basic CRUD operations for campaigns
- [ ] Database migrations created

### Week 2
- [ ] LLM service integrated (OpenAI/Qwen)
- [ ] Conversation engine working
- [ ] Campaign orchestrator basic version
- [ ] Email delivery working (SendGrid)

### Week 3
- [ ] WhatsApp integration (Twilio)
- [ ] SMS integration
- [ ] Multi-channel coordination logic
- [ ] Behavioral analysis engine

### Week 4
- [ ] AAR generation working
- [ ] Real-time WebSocket updates
- [ ] Audit logging system
- [ ] Voice synthesis (optional)

### Week 5-8
- [ ] Security hardening
- [ ] Performance optimization
- [ ] Frontend-backend integration
- [ ] End-to-end testing
- [ ] Deployment preparation

---

**This plan transforms your minimal backend into a production-ready enterprise API in 8-12 weeks. Start with Week 1 and build incrementally.**

**Focus on getting P0 features working first, then iterate.**

**Good luck! 🚀**
