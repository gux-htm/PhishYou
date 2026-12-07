"""
Enhanced PhishYou Models v2 - Enterprise AI-Driven Platform

This module contains the enhanced data models for the enterprise-grade
AI-driven multi-platform social engineering simulation platform.

Core entities:
- Organization: Multi-tenant root entity
- User: Authentication and RBAC
- Campaign: AI-driven phishing simulations
- Target: People being trained
- Persona: AI character templates
- Message: Conversation logs
- Analytics: Behavioral metrics

These models support:
- Multi-platform delivery (Email, WhatsApp, SMS, Voice)
- AI conversation orchestration
- Behavioral analysis and resistance scoring
- After-Action Reports (AAR)
- Threat intelligence mining
"""

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from typing import Optional
import uuid
import enum

from core.database import Base

# Export all models and enums
__all__ = [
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
    'CampaignAnalytics',
    'ConsentRecord',
]


# ============================================================================
# ENUMS
# ============================================================================

class UserRole(enum.Enum):
    """User roles with different permission levels."""
    CISO = "ciso"                       # Full system access
    SECURITY_MANAGER = "security_manager"  # Manage campaigns, view reports
    TRAINER = "trainer"                 # Create campaigns, view reports
    AUDITOR = "auditor"                 # View reports and audit logs
    EMPLOYEE = "employee"               # View own training results


class CampaignStatus(enum.Enum):
    """Campaign lifecycle states."""
    DRAFT = "draft"                     # Being created
    PENDING_APPROVAL = "pending_approval"  # Submitted for review
    APPROVED = "approved"               # Approved, ready to launch
    ACTIVE = "active"                   # Currently running
    PAUSED = "paused"                   # Temporarily stopped
    COMPLETED = "completed"             # Finished successfully
    HALTED = "halted"                   # Stopped early
    CANCELLED = "cancelled"             # Cancelled before start


class PersistenceTier(enum.Enum):
    """AI persistence/aggression levels."""
    A = "A"  # Aggressive - unlimited follow-ups, fast escalation
    B = "B"  # Balanced - 2-3 follow-ups, medium escalation
    C = "C"  # Cautious - 1 follow-up, slow escalation, more defensive


class MessagePlatform(enum.Enum):
    """Communication platforms supported."""
    EMAIL = "email"
    WHATSAPP = "whatsapp"
    SMS = "sms"
    VOICE = "voice"
    LINKEDIN = "linkedin"
    INSTAGRAM = "instagram"


class MessageDirection(enum.Enum):
    """Message direction in conversation."""
    OUTBOUND = "outbound"  # AI → Target
    INBOUND = "inbound"    # Target → AI


# ============================================================================
# CORE MODELS
# ============================================================================

class Organization(Base):
    """
    Organization - Multi-tenant root entity.
    
    Each organization has:
    - Isolated data and users
    - Custom settings and compliance config
    - Separate billing and usage tracking
    """
    __tablename__ = 'organizations_v2'
    
    # Primary Key
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    
    # Basic Info
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    is_fictional: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Settings (JSON)
    settings: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    compliance_config: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    retention_days: Mapped[int] = mapped_column(Integer, default=180, nullable=False)
    
    # Contact
    contact_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    contact_phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        onupdate=datetime.utcnow,
        nullable=True
    )
    
    # Relationships
    users: Mapped[list["User"]] = relationship(
        "User",
        back_populates="organization",
        cascade="all, delete-orphan"
    )
    campaigns: Mapped[list["Campaign"]] = relationship(
        "Campaign",
        back_populates="organization",
        cascade="all, delete-orphan"
    )
    targets: Mapped[list["Target"]] = relationship(
        "Target",
        back_populates="organization",
        cascade="all, delete-orphan"
    )
    personas: Mapped[list["Persona"]] = relationship(
        "Persona",
        back_populates="organization",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<Organization {self.name} ({self.slug})>"


class User(Base):
    """
    User - Authentication and authorization entity.
    
    Supports:
    - Role-based access control (RBAC)
    - Multi-organization isolation
    - Session management
    - Password policies
    """
    __tablename__ = 'users_v2'
    
    # Primary Key
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    
    # Foreign Keys
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey('organizations_v2.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Authentication
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_temporary_password: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Profile
    full_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    role: Mapped[UserRole] = mapped_column(SQLEnum(UserRole), nullable=False)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_email_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Activity Tracking
    last_login: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    login_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        onupdate=datetime.utcnow,
        nullable=True
    )
    
    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="users")
    created_campaigns: Mapped[list["Campaign"]] = relationship(
        "Campaign",
        back_populates="creator",
        foreign_keys="Campaign.creator_id"
    )
    
    def __repr__(self):
        return f"<User {self.email} ({self.role.value})>"
    
    def has_permission(self, permission: str) -> bool:
        """Check if user has specific permission."""
        permissions = {
            UserRole.CISO: ['all'],
            UserRole.SECURITY_MANAGER: [
                'view_campaigns', 'create_campaigns', 'manage_campaigns',
                'view_reports', 'view_analytics', 'view_audit'
            ],
            UserRole.TRAINER: [
                'create_campaigns', 'view_own_campaigns',
                'view_reports', 'view_analytics'
            ],
            UserRole.AUDITOR: [
                'view_reports', 'view_audit', 'view_analytics'
            ],
            UserRole.EMPLOYEE: ['view_own_results']
        }
        user_perms = permissions.get(self.role, [])
        return 'all' in user_perms or permission in user_perms


class Campaign(Base):
    """
    Campaign - AI-driven phishing simulation.
    
    Orchestrates:
    - Multi-platform attacks (email, WhatsApp, SMS, voice)
    - AI persona behavior
    - Target assignment and tracking
    - Real-time metrics
    """
    __tablename__ = 'campaigns_v2'
    
    # Primary Key
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    
    # Foreign Keys
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey('organizations_v2.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    creator_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey('users_v2.id', ondelete='SET NULL'),
        nullable=True
    )
    
    # Basic Info
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[CampaignStatus] = mapped_column(
        SQLEnum(CampaignStatus),
        default=CampaignStatus.DRAFT,
        nullable=False,
        index=True
    )
    tier: Mapped[PersistenceTier] = mapped_column(
        SQLEnum(PersistenceTier),
        default=PersistenceTier.B,
        nullable=False
    )
    
    # AI Configuration (JSON)
    personas: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    trigger_config: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    platform_config: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    # Scheduling
    start_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    due_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Authorization
    authorization_documented: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    authorization_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Metrics (cached counters)
    target_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    compromised_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    defended_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        onupdate=datetime.utcnow,
        nullable=True
    )
    
    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="campaigns")
    creator: Mapped[Optional["User"]] = relationship(
        "User",
        foreign_keys=[creator_id],
        back_populates="created_campaigns"
    )
    targets: Mapped[list["CampaignTarget"]] = relationship(
        "CampaignTarget",
        back_populates="campaign",
        cascade="all, delete-orphan"
    )
    messages: Mapped[list["Message"]] = relationship(
        "Message",
        back_populates="campaign",
        cascade="all, delete-orphan"
    )
    analytics: Mapped[Optional["CampaignAnalytics"]] = relationship(
        "CampaignAnalytics",
        back_populates="campaign",
        uselist=False,
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<Campaign {self.name} ({self.status.value})>"


class Target(Base):
    """
    Target - Person participating in training.
    
    Tracks:
    - Contact information
    - Consent status
    - Psychological profile (learned)
    - Vulnerability scores
    """
    __tablename__ = 'targets_v2'
    
    # Primary Key
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    
    # Foreign Keys
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey('organizations_v2.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Contact Info
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    full_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # Profile
    department: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    role: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # Consent
    consent_given: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    consent_withdrawn: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Psychological Profile (learned over campaigns)
    psychological_profile: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    vulnerability_score: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        onupdate=datetime.utcnow,
        nullable=True
    )
    
    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="targets")
    campaign_assignments: Mapped[list["CampaignTarget"]] = relationship(
        "CampaignTarget",
        back_populates="target",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<Target {self.email}>"


class CampaignTarget(Base):
    """
    CampaignTarget - Join table tracking target performance in specific campaign.
    
    Metrics:
    - Resistance score (0.0 - 1.0)
    - Engagement statistics
    - Time-to-compromise
    - Defense actions taken
    """
    __tablename__ = 'campaign_targets_v2'
    
    # Primary Key
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    
    # Foreign Keys
    campaign_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey('campaigns_v2.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    target_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey('targets_v2.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Status
    status: Mapped[str] = mapped_column(String(50), default='pending', nullable=False, index=True)
    # Statuses: pending, engaged, compromised, defended, blocked
    
    # Behavioral Metrics
    resistance_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    
    # Engagement Stats
    messages_sent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    messages_received: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    clicks: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Time Metrics (seconds)
    time_to_compromise: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    time_to_defense: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    # Evidence (JSON)
    compromise_evidence: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    defense_actions: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    
    # Timestamps
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )
    first_interaction_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    compromised_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    defended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    campaign: Mapped["Campaign"] = relationship("Campaign", back_populates="targets")
    target: Mapped["Target"] = relationship("Target", back_populates="campaign_assignments")
    
    def __repr__(self):
        return f"<CampaignTarget {self.status}>"


class Persona(Base):
    """
    Persona - AI character template.
    
    Defines:
    - Character role and behavior
    - System prompts for LLM
    - Tone and communication style
    - Preferred psychological triggers
    """
    __tablename__ = 'personas_v2'
    
    # Primary Key
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    
    # Foreign Keys
    organization_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey('organizations_v2.id', ondelete='CASCADE'),
        nullable=True  # Null = global persona
    )
    
    # Basic Info
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # AI Configuration
    system_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    tone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    language: Mapped[str] = mapped_column(String(10), default='en', nullable=False)
    
    # Behavioral Traits (0.0 - 1.0)
    urgency_level: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    authority_level: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    persistence_level: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    
    # Configuration (JSON)
    preferred_triggers: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    communication_style: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    # Metadata
    is_global: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    # Usage Stats
    times_used: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    average_effectiveness: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        onupdate=datetime.utcnow,
        nullable=True
    )
    
    # Relationships
    organization: Mapped[Optional["Organization"]] = relationship("Organization", back_populates="personas")
    
    def __repr__(self):
        return f"<Persona {self.name} ({self.role})>"


class Message(Base):
    """
    Message - Immutable conversation log.
    
    Records:
    - All AI and target communications
    - Platform-specific metadata
    - Tracking data (opens, clicks)
    - AI context (persona, triggers used)
    """
    __tablename__ = 'messages_v2'
    
    # Primary Key
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    
    # Foreign Keys
    campaign_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey('campaigns_v2.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    target_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey('targets_v2.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Message Classification
    platform: Mapped[MessagePlatform] = mapped_column(
        SQLEnum(MessagePlatform),
        nullable=False,
        index=True
    )
    direction: Mapped[MessageDirection] = mapped_column(
        SQLEnum(MessageDirection),
        nullable=False
    )
    
    # Content
    subject: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)  # Email only
    content: Mapped[str] = mapped_column(Text, nullable=False)
    html_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # Email only
    message_metadata: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    # AI Context (outbound only)
    persona_used: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    triggers_used: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    
    # Tracking
    delivered: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    clicked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # External IDs
    external_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        index=True
    )
    
    # Relationships
    campaign: Mapped["Campaign"] = relationship("Campaign", back_populates="messages")
    
    def __repr__(self):
        return f"<Message {self.platform.value} {self.direction.value}>"


class CampaignAnalytics(Base):
    """
    CampaignAnalytics - Aggregated campaign metrics.
    
    Stores:
    - Real-time statistics
    - Behavioral analysis results
    - Trigger effectiveness
    - Time-series data
    """
    __tablename__ = 'campaign_analytics_v2'
    
    # Primary Key
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    
    # Foreign Keys
    campaign_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey('campaigns_v2.id', ondelete='CASCADE'),
        unique=True,
        nullable=False
    )
    
    # Aggregate Metrics
    total_targets: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_messages: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    average_resistance: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    
    # Platform Breakdown (JSON)
    platform_stats: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    # Trigger Effectiveness (JSON)
    trigger_effectiveness: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    # Time-Series Data (JSON)
    timeline_data: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        onupdate=datetime.utcnow,
        nullable=True
    )
    
    # Relationships
    campaign: Mapped["Campaign"] = relationship("Campaign", back_populates="analytics")
    
    def __repr__(self):
        return f"<CampaignAnalytics for campaign {self.campaign_id}>"


class ConsentRecord(Base):
    """
    ConsentRecord - Legal consent tracking.
    
    Records:
    - Consent decisions
    - Timestamps and versions
    - Withdrawal history
    """
    __tablename__ = 'consent_records_v2'
    
    # Primary Key
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    
    # Foreign Keys
    target_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey('targets_v2.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    campaign_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey('campaigns_v2.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Consent Data
    decision: Mapped[str] = mapped_column(String(20), nullable=False)  # granted, declined, withdrawn
    notice_version: Mapped[str] = mapped_column(String(20), default='v1', nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )
    
    def __repr__(self):
        return f"<ConsentRecord {self.decision}>"
