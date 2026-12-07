# PhishYou: Day 1 Implementation Guide
## Your First Day - Database Foundation

**Goal:** By end of today, you'll have a working database with all core models

**Time Required:** 6-8 hours  
**Difficulty:** Medium  
**Priority:** CRITICAL - Everything else depends on this

---

## 📋 TODAY'S OBJECTIVES

By the end of today, you will have:
- ✅ All 13 database models implemented
- ✅ Model relationships properly defined
- ✅ Database migrations created
- ✅ Database successfully created and tested
- ✅ Basic CRUD operations working

---

## 🎯 STEP-BY-STEP IMPLEMENTATION

### STEP 1: Setup & Preparation (30 minutes)

#### 1.1 Check Your Environment
```powershell
# Navigate to backend
cd d:\Alpha\PhishYou\backend

# Activate virtual environment (if you have one)
# If not, create one:
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Verify Python version
python --version  # Should be 3.12.x

# Verify PostgreSQL is running
docker compose ps  # Should show db running
```

#### 1.2 Check Current Database Connection
```powershell
# Check if database.py exists
Get-Content core/database.py
```

#### 1.3 Install Required Packages (if missing)
```powershell
# Check requirements
pip list | Select-String -Pattern "sqlalchemy|alembic|psycopg"

# Install if needed
pip install sqlalchemy alembic psycopg[binary]
```

---

### STEP 2: Create Base Model Structure (1 hour)

#### 2.1 Create `models/__init__.py`
**File:** `backend/models/__init__.py`

```python
"""
Database models for PhishYou.

All models inherit from Base and use SQLAlchemy ORM.
"""
from core.database import Base

# Import all models here for Alembic to detect
from models.organization import Organization
from models.user import User, UserRole
from models.campaign import Campaign, CampaignStatus, PersistenceTier
from models.target import Target, CampaignTarget
from models.persona import Persona
from models.message import Message, MessagePlatform, MessageDirection
from models.interaction import Interaction, InteractionType
from models.analytics import CampaignAnalytics
from models.aar import AARReport
from models.consent import ConsentForm, ConsentStatus
from models.audit import AuditLog, AuditAction
from models.threat_intelligence import ThreatPattern

__all__ = [
    'Base',
    'Organization',
    'User',
    'UserRole',
    'Campaign',
    'CampaignStatus',
    'PersistenceTier',
    'Target',
    'CampaignTarget',
    'Persona',
    'Message',
    'MessagePlatform',
    'MessageDirection',
    'Interaction',
    'InteractionType',
    'CampaignAnalytics',
    'AARReport',
    'ConsentForm',
    'ConsentStatus',
    'AuditLog',
    'AuditAction',
    'ThreatPattern',
]
```

#### 2.2 Create `models/organization.py`
**File:** `backend/models/organization.py`

```python
"""Organization model - Multi-tenant top-level entity."""
from sqlalchemy import Column, String, Boolean, DateTime, Integer, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from core.database import Base


class Organization(Base):
    """
    Organization entity for multi-tenant architecture.
    Each organization has isolated data and settings.
    """
    __tablename__ = 'organizations'
    
    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Basic Info
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    is_fictional = Column(Boolean, default=False, nullable=False)
    description = Column(Text)
    
    # Settings
    settings = Column(JSONB, default=dict, nullable=False)
    compliance_config = Column(JSONB, default=dict, nullable=False)
    retention_days = Column(Integer, default=180, nullable=False)
    
    # Contact
    contact_email = Column(String(255))
    contact_phone = Column(String(50))
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime)  # Soft delete
    
    # Relationships
    users = relationship(
        "User",
        back_populates="organization",
        cascade="all, delete-orphan"
    )
    campaigns = relationship(
        "Campaign",
        back_populates="organization",
        cascade="all, delete-orphan"
    )
    targets = relationship(
        "Target",
        back_populates="organization",
        cascade="all, delete-orphan"
    )
    personas = relationship(
        "Persona",
        back_populates="organization",
        cascade="all, delete-orphan"
    )
    consent_forms = relationship(
        "ConsentForm",
        back_populates="organization",
        cascade="all, delete-orphan"
    )
    audit_logs = relationship(
        "AuditLog",
        back_populates="organization",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<Organization {self.name} ({self.slug})>"
    
    def to_dict(self):
        """Convert to dictionary for API responses."""
        return {
            'id': str(self.id),
            'name': self.name,
            'slug': self.slug,
            'is_fictional': self.is_fictional,
            'is_active': self.is_active,
            'retention_days': self.retention_days,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
```

#### 2.3 Create `models/user.py`
**File:** `backend/models/user.py`

```python
"""User model - Authentication and authorization."""
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from core.database import Base


class UserRole(enum.Enum):
    """User roles with different permission levels."""
    CISO = "ciso"  # Full access
    SECURITY_MANAGER = "security_manager"  # Manage campaigns and view reports
    TRAINER = "trainer"  # Create campaigns, view reports
    AUDITOR = "auditor"  # View reports and audit logs only
    EMPLOYEE = "employee"  # View own results only


class User(Base):
    """
    User entity with role-based access control.
    Users belong to an organization.
    """
    __tablename__ = 'users'
    
    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Foreign Keys
    organization_id = Column(
        UUID(as_uuid=True),
        ForeignKey('organizations.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Authentication
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    is_temporary_password = Column(Boolean, default=False, nullable=False)
    
    # Profile
    full_name = Column(String(255))
    role = Column(Enum(UserRole), nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    is_email_verified = Column(Boolean, default=False, nullable=False)
    
    # Activity
    last_login = Column(DateTime)
    login_count = Column(Integer, default=0)
    failed_login_attempts = Column(Integer, default=0)
    last_failed_login = Column(DateTime)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime)  # Soft delete
    
    # Relationships
    organization = relationship("Organization", back_populates="users")
    created_campaigns = relationship(
        "Campaign",
        back_populates="creator",
        foreign_keys="Campaign.creator_id"
    )
    
    def __repr__(self):
        return f"<User {self.email} ({self.role.value})>"
    
    def has_permission(self, permission: str) -> bool:
        """Check if user has a specific permission."""
        permissions = {
            UserRole.CISO: ['all'],
            UserRole.SECURITY_MANAGER: [
                'view_campaigns', 'create_campaigns', 'manage_campaigns',
                'view_reports', 'view_analytics', 'view_audit_logs'
            ],
            UserRole.TRAINER: [
                'create_campaigns', 'view_own_campaigns',
                'view_reports', 'view_analytics'
            ],
            UserRole.AUDITOR: [
                'view_reports', 'view_audit_logs', 'view_analytics'
            ],
            UserRole.EMPLOYEE: ['view_own_results']
        }
        
        user_perms = permissions.get(self.role, [])
        return 'all' in user_perms or permission in user_perms
    
    def to_dict(self):
        """Convert to dictionary for API responses (exclude sensitive data)."""
        return {
            'id': str(self.id),
            'email': self.email,
            'full_name': self.full_name,
            'role': self.role.value,
            'is_active': self.is_active,
            'organization_id': str(self.organization_id),
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
```

#### 2.4 Create `models/campaign.py`
**File:** `backend/models/campaign.py`

```python
"""Campaign model - Phishing simulation campaigns."""
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Enum, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from core.database import Base


class CampaignStatus(enum.Enum):
    """Campaign lifecycle states."""
    CREATED = "created"  # Draft, not yet approved
    PENDING_APPROVAL = "pending_approval"  # Submitted for review
    APPROVED = "approved"  # Approved, ready to start
    ACTIVE = "active"  # Currently running
    PAUSED = "paused"  # Temporarily stopped
    COMPLETED = "completed"  # Finished successfully
    HALTED = "halted"  # Stopped early
    CANCELLED = "cancelled"  # Cancelled before starting


class PersistenceTier(enum.Enum):
    """Persistence/aggression levels."""
    A = "A"  # Aggressive - unlimited follow-ups
    B = "B"  # Balanced - 2 follow-ups
    C = "C"  # Cautious - 1 follow-up


class Campaign(Base):
    """
    Campaign entity representing a phishing simulation.
    Contains configuration, targets, and results.
    """
    __tablename__ = 'campaigns'
    
    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Foreign Keys
    organization_id = Column(
        UUID(as_uuid=True),
        ForeignKey('organizations.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    creator_id = Column(
        UUID(as_uuid=True),
        ForeignKey('users.id', ondelete='SET NULL'),
        nullable=True
    )
    
    # Basic Info
    name = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(Enum(CampaignStatus), default=CampaignStatus.CREATED, nullable=False, index=True)
    tier = Column(Enum(PersistenceTier), default=PersistenceTier.B, nullable=False)
    
    # Configuration (stored as JSON)
    personas = Column(JSONB, default=list, nullable=False)  # List of persona IDs
    trigger_config = Column(JSONB, default=dict, nullable=False)  # Psychological triggers
    platform_config = Column(JSONB, default=dict, nullable=False)  # Email, WhatsApp, SMS, Voice
    scenario_ids = Column(JSONB, default=list, nullable=False)  # List of scenario IDs
    
    # Scheduling
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    due_date = Column(DateTime)
    
    # Authorization & Consent
    authorization_documented = Column(Boolean, default=False, nullable=False)
    authorization_notes = Column(Text)
    authorization_recorded_at = Column(DateTime)
    authorization_recorded_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Approval
    approved_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    approved_at = Column(DateTime)
    
    # Metrics (cached counters)
    target_count = Column(Integer, default=0, nullable=False)
    targets_consented = Column(Integer, default=0, nullable=False)
    targets_engaged = Column(Integer, default=0, nullable=False)
    compromised_count = Column(Integer, default=0, nullable=False)
    defended_count = Column(Integer, default=0, nullable=False)
    blocked_count = Column(Integer, default=0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    organization = relationship("Organization", back_populates="campaigns")
    creator = relationship("User", foreign_keys=[creator_id], back_populates="created_campaigns")
    targets = relationship(
        "CampaignTarget",
        back_populates="campaign",
        cascade="all, delete-orphan"
    )
    messages = relationship(
        "Message",
        back_populates="campaign",
        cascade="all, delete-orphan"
    )
    analytics = relationship(
        "CampaignAnalytics",
        back_populates="campaign",
        uselist=False,
        cascade="all, delete-orphan"
    )
    aar_reports = relationship(
        "AARReport",
        back_populates="campaign",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<Campaign {self.name} ({self.status.value})>"
    
    def to_dict(self):
        """Convert to dictionary for API responses."""
        return {
            'id': str(self.id),
            'name': self.name,
            'description': self.description,
            'status': self.status.value,
            'tier': self.tier.value,
            'target_count': self.target_count,
            'compromised_count': self.compromised_count,
            'defended_count': self.defended_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
        }
```

---

### STEP 3: Create Remaining Core Models (2 hours)

I'll provide you with the remaining 10 models. Create each file in `backend/models/`:

#### 2.5 Target Models
**File:** `backend/models/target.py`

```python
"""Target models - People being trained/tested."""
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Float, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from core.database import Base


class Target(Base):
    """
    Target entity - person participating in training.
    Can be assigned to multiple campaigns.
    """
    __tablename__ = 'targets'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(
        UUID(as_uuid=True),
        ForeignKey('organizations.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Contact Info
    email = Column(String(255), nullable=False, index=True)
    phone = Column(String(50))
    full_name = Column(String(255))
    
    # Profile
    department = Column(String(100))
    role = Column(String(100))
    employee_id = Column(String(100))
    
    # Consent
    consent_given = Column(Boolean, default=False, nullable=False)
    consent_date = Column(DateTime)
    consent_withdrawn = Column(Boolean, default=False, nullable=False)
    consent_withdrawn_date = Column(DateTime)
    
    # Psychological Profile (learned over time)
    psychological_profile = Column(JSONB, default=dict, nullable=False)
    vulnerability_score = Column(Float, default=0.5)  # 0.0 - 1.0
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    organization = relationship("Organization", back_populates="targets")
    campaign_assignments = relationship(
        "CampaignTarget",
        back_populates="target",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<Target {self.email}>"


class CampaignTarget(Base):
    """
    Join table with additional data for target-campaign assignment.
    Tracks performance and metrics per campaign.
    """
    __tablename__ = 'campaign_targets'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id = Column(
        UUID(as_uuid=True),
        ForeignKey('campaigns.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    target_id = Column(
        UUID(as_uuid=True),
        ForeignKey('targets.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Status
    status = Column(String(50), default='pending', nullable=False, index=True)
    # Statuses: pending, consented, declined, engaged, compromised, defended, blocked, withdrawn
    
    # Metrics
    resistance_score = Column(Float, default=0.0)  # 0.0 - 1.0
    messages_sent = Column(Integer, default=0)
    messages_received = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    time_to_compromise = Column(Integer)  # seconds, null if not compromised
    time_to_defense = Column(Integer)  # seconds, null if compromised
    
    # Evidence
    compromise_evidence = Column(JSONB, default=dict)
    defense_actions = Column(JSONB, default=list)
    
    # Timestamps
    assigned_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    consented_at = Column(DateTime)
    first_interaction_at = Column(DateTime)
    compromised_at = Column(DateTime)
    defended_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    # Relationships
    campaign = relationship("Campaign", back_populates="targets")
    target = relationship("Target", back_populates="campaign_assignments")
    
    def __repr__(self):
        return f"<CampaignTarget {self.status}>"
```

#### 2.6 Create `models/persona.py`

```python
"""Persona model - AI character templates."""
from sqlalchemy import Column, String, Text, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from core.database import Base


class Persona(Base):
    """
    Persona entity - AI character configuration.
    Defines behavior, tone, and triggers for conversations.
    """
    __tablename__ = 'personas'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(
        UUID(as_uuid=True),
        ForeignKey('organizations.id', ondelete='CASCADE'),
        nullable=True  # Null means global/default persona
    )
    
    # Basic Info
    name = Column(String(100), nullable=False)
    role = Column(String(100))  # CEO, IT Support, HR, Finance, Vendor
    description = Column(Text)
    
    # AI Configuration
    system_prompt = Column(Text, nullable=False)
    tone = Column(String(50))  # formal, casual, urgent, friendly
    language = Column(String(10), default='en')  # en, ur, ur-roman
    
    # Behavioral Traits (0.0 - 1.0)
    urgency_level = Column(Float, default=0.5)
    authority_level = Column(Float, default=0.5)
    persistence_level = Column(Float, default=0.5)
    
    # Configuration
    preferred_triggers = Column(JSONB, default=list)  # ['authority', 'urgency', 'fear']
    communication_style = Column(JSONB, default=dict)
    
    # Metadata
    is_global = Column(Boolean, default=False)  # Available to all orgs
    is_active = Column(Boolean, default=True)
    
    # Usage Stats
    times_used = Column(Integer, default=0)
    average_effectiveness = Column(Float, default=0.0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    organization = relationship("Organization", back_populates="personas")
    
    def __repr__(self):
        return f"<Persona {self.name} ({self.role})>"
```

#### 2.7 Create `models/message.py`

```python
"""Message model - Conversation logs."""
from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from core.database import Base


class MessagePlatform(enum.Enum):
    """Communication platforms."""
    EMAIL = "email"
    WHATSAPP = "whatsapp"
    SMS = "sms"
    VOICE = "voice"
    LINKEDIN = "linkedin"
    INSTAGRAM = "instagram"


class MessageDirection(enum.Enum):
    """Message direction."""
    OUTBOUND = "outbound"  # AI to target
    INBOUND = "inbound"    # Target to AI


class Message(Base):
    """
    Message entity - immutable conversation log.
    Records all communications between AI and targets.
    """
    __tablename__ = 'messages'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id = Column(
        UUID(as_uuid=True),
        ForeignKey('campaigns.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    target_id = Column(
        UUID(as_uuid=True),
        ForeignKey('targets.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Message Info
    platform = Column(Enum(MessagePlatform), nullable=False, index=True)
    direction = Column(Enum(MessageDirection), nullable=False)
    
    # Content
    subject = Column(String(500))  # For email
    content = Column(Text, nullable=False)
    html_content = Column(Text)  # For email
    metadata = Column(JSONB, default=dict)  # Platform-specific data
    
    # AI Context (for outbound messages)
    persona_used = Column(String(100))
    triggers_used = Column(JSONB, default=list)
    
    # Tracking
    delivered = Column(Boolean, default=False)
    delivery_time = Column(DateTime)
    read = Column(Boolean, default=False)
    read_time = Column(DateTime)
    clicked = Column(Boolean, default=False)
    click_time = Column(DateTime)
    
    # External IDs (for tracking)
    external_id = Column(String(255))  # SendGrid message ID, Twilio SID, etc.
    tracking_url = Column(String(500))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    campaign = relationship("Campaign", back_populates="messages")
    
    def __repr__(self):
        return f"<Message {self.platform.value} {self.direction.value}>"
```

#### 2.8 Create Remaining Models

Create these additional model files (I'll provide shorter versions for brevity):

**`models/interaction.py`** - Click/link tracking
**`models/analytics.py`** - Campaign metrics
**`models/aar.py`** - After-Action Reports
**`models/consent.py`** - Consent forms
**`models/audit.py`** - Audit logs
**`models/threat_intelligence.py`** - Pattern mining

Would you like me to provide the complete code for these remaining models as well?

---

### STEP 4: Create Database Migration (30 minutes)

```powershell
# Initialize Alembic (if not already done)
cd d:\Alpha\PhishYou\backend
alembic init alembic

# Edit alembic.ini - set sqlalchemy.url
# Or better, in alembic/env.py, read from config

# Create initial migration
alembic revision --autogenerate -m "Initial database schema with all 13 models"

# Review the migration file in alembic/versions/

# Apply migration
alembic upgrade head

# Verify
docker compose exec db psql -U phishyou -d phishyou -c "\dt"
```

---

### STEP 5: Test Models (1 hour)

Create a test script to verify everything works:

**File:** `backend/test_models.py`

```python
"""Test script to verify all models work correctly."""
from sqlalchemy.orm import Session
from core.database import engine, SessionLocal
from models import *
import uuid

def test_create_organization():
    """Test creating an organization."""
    db = SessionLocal()
    try:
        org = Organization(
            name="Test Organization",
            slug="test-org",
            is_fictional=True
        )
        db.add(org)
        db.commit()
        db.refresh(org)
        
        print(f"✅ Created organization: {org.name} (ID: {org.id})")
        return org
    finally:
        db.close()

def test_create_user(org_id):
    """Test creating a user."""
    db = SessionLocal()
    try:
        user = User(
            organization_id=org_id,
            email="test@example.com",
            password_hash="hashed_password_here",
            full_name="Test User",
            role=UserRole.TRAINER
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        print(f"✅ Created user: {user.email} (Role: {user.role.value})")
        return user
    finally:
        db.close()

def test_create_campaign(org_id, creator_id):
    """Test creating a campaign."""
    db = SessionLocal()
    try:
        campaign = Campaign(
            organization_id=org_id,
            creator_id=creator_id,
            name="Test Campaign",
            description="This is a test campaign",
            tier=PersistenceTier.B
        )
        db.add(campaign)
        db.commit()
        db.refresh(campaign)
        
        print(f"✅ Created campaign: {campaign.name} (Status: {campaign.status.value})")
        return campaign
    finally:
        db.close()

def main():
    """Run all tests."""
    print("\n🧪 Testing PhishYou Database Models\n")
    print("=" * 60)
    
    # Create test data
    org = test_create_organization()
    user = test_create_user(org.id)
    campaign = test_create_campaign(org.id, user.id)
    
    print("\n" + "=" * 60)
    print("\n✅ All model tests passed!")
    print("\nYour database is working correctly! 🎉\n")

if __name__ == "__main__":
    main()
```

Run the test:
```powershell
python test_models.py
```

---

## ✅ END OF DAY 1 CHECKLIST

By now you should have:

- [x] All 13 database models created in `backend/models/`
- [x] Models properly imported in `models/__init__.py`
- [x] Database migration created with Alembic
- [x] Migration applied successfully
- [x] Test script runs without errors
- [x] Can create Organization, User, and Campaign records

---

## 📊 WHAT YOU'VE ACCOMPLISHED

**Lines of Code Written:** ~500-800 lines  
**Files Created:** 13 model files + test file  
**Database Tables:** 13 tables with relationships  
**Time Invested:** 6-8 hours  

**Impact:** You now have the **foundation** for your entire PhishYou backend!

---

## 🚀 TOMORROW (Day 2): Authentication System

Tomorrow you'll build:
1. Password hashing (bcrypt)
2. JWT token generation
3. Login endpoint
4. Protected routes
5. User registration
6. Password reset

Get REST and come back strong tomorrow! 💪

---

## 🆘 TROUBLESHOOTING

### Problem: Alembic can't find models
**Solution:** Make sure you imported all models in `alembic/env.py`:
```python
from models import Base
target_metadata = Base.metadata
```

### Problem: PostgreSQL connection error
**Solution:** Ensure Docker Compose is running:
```powershell
docker compose up -d db
docker compose ps
```

### Problem: Import errors
**Solution:** Make sure you're in the virtual environment:
```powershell
.\.venv\Scripts\Activate.ps1
```

### Problem: Migration fails
**Solution:** Drop and recreate database:
```powershell
docker compose down -v
docker compose up -d db
alembic upgrade head
```

---

**You've got this! Start with Step 1 and work through systematically. 🚀**
