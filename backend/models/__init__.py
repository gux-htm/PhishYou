"""Tenant records with composite foreign keys to prevent mixed-tenant links."""
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, ForeignKeyConstraint, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from core.database import Base, now, uid


class Organization(Base):
    __tablename__ = 'organizations'
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    slug: Mapped[str] = mapped_column(String(80), unique=True)
    name: Mapped[str] = mapped_column(String(160))
    demo: Mapped[bool] = mapped_column(Boolean, default=False)
    retention_days: Mapped[int] = mapped_column(default=180)
    audit_retention_days: Mapped[int] = mapped_column(default=365)


class Owned:
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    organization_id: Mapped[str] = mapped_column(ForeignKey('organizations.id'), index=True)
    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), default=now)


def owned_key(table):
    return UniqueConstraint('organization_id', 'id', name=f'uq_{table}_tenant_id')


def link(field, table):
    return ForeignKeyConstraint(['organization_id', field], [f'{table}.organization_id', f'{table}.id'])


class Department(Owned, Base):
    __tablename__ = 'departments'
    __table_args__ = (owned_key('departments'), UniqueConstraint('organization_id', 'name'))
    name: Mapped[str] = mapped_column(String(120))


class User(Owned, Base):
    __tablename__ = 'users'
    __table_args__ = (owned_key('users'), UniqueConstraint('organization_id', 'email'), link('department_id', 'departments'))
    name: Mapped[str] = mapped_column(String(160))
    email: Mapped[str] = mapped_column(String(254))
    role: Mapped[str] = mapped_column(String(20))
    password_hash: Mapped[str] = mapped_column(Text)
    active: Mapped[bool] = mapped_column(default=True)
    must_change_password: Mapped[bool] = mapped_column(default=True)
    department_id: Mapped[str | None] = mapped_column(String(36), nullable=True)


class AuthSession(Owned, Base):
    __tablename__ = 'auth_sessions'
    __table_args__ = (owned_key('auth_sessions'), link('user_id', 'users'))
    user_id: Mapped[str] = mapped_column(String(36))
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    csrf_token: Mapped[str] = mapped_column(String(100))
    expires_at: Mapped[object] = mapped_column(DateTime(timezone=True))
    last_seen: Mapped[object] = mapped_column(DateTime(timezone=True), default=now)


class LoginAttempt(Base):
    __tablename__ = 'login_attempts'
    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    window_start: Mapped[object] = mapped_column(DateTime(timezone=True), default=now)
    count: Mapped[int] = mapped_column(default=0)


class Policy(Owned, Base):
    __tablename__ = 'policies'
    __table_args__ = (owned_key('policies'), link('author_id', 'users'))
    author_id: Mapped[str] = mapped_column(String(36))
    title: Mapped[str] = mapped_column(String(160))
    source: Mapped[str] = mapped_column(String(300))
    section: Mapped[str] = mapped_column(String(120))
    text: Mapped[str] = mapped_column(Text)
    version: Mapped[int] = mapped_column(default=1)
    family_id: Mapped[str] = mapped_column(String(36), default=uid)
    status: Mapped[str] = mapped_column(String(20), default='draft')


class Scenario(Owned, Base):
    __tablename__ = 'scenarios'
    __table_args__ = (owned_key('scenarios'), link('author_id', 'users'), link('policy_id', 'policies'))
    author_id: Mapped[str] = mapped_column(String(36))
    title: Mapped[str] = mapped_column(String(160))
    objective: Mapped[str] = mapped_column(String(120))
    difficulty: Mapped[str] = mapped_column(String(20), default='standard')
    suspicious: Mapped[bool] = mapped_column(Boolean)
    verification_required: Mapped[bool] = mapped_column(Boolean, default=True)
    policy_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    variants: Mapped[dict] = mapped_column(JSON)
    version: Mapped[int] = mapped_column(default=1)
    family_id: Mapped[str] = mapped_column(String(36), default=uid)
    status: Mapped[str] = mapped_column(String(20), default='draft')


class Campaign(Owned, Base):
    __tablename__ = 'campaigns'
    __table_args__ = (owned_key('campaigns'), link('author_id', 'users'))
    author_id: Mapped[str] = mapped_column(String(36))
    name: Mapped[str] = mapped_column(String(160))
    status: Mapped[str] = mapped_column(String(20), default='draft')
    due_at: Mapped[object] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    authorized: Mapped[bool] = mapped_column(default=False)
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)


class CampaignItem(Owned, Base):
    __tablename__ = 'campaign_items'
    __table_args__ = (owned_key('campaign_items'), link('campaign_id', 'campaigns'), link('scenario_id', 'scenarios'), UniqueConstraint('campaign_id', 'scenario_id'))
    campaign_id: Mapped[str] = mapped_column(String(36))
    scenario_id: Mapped[str] = mapped_column(String(36))
    position: Mapped[int] = mapped_column(Integer)


class Assignment(Owned, Base):
    __tablename__ = 'assignments'
    __table_args__ = (owned_key('assignments'), link('campaign_id', 'campaigns'), link('user_id', 'users'), UniqueConstraint('campaign_id', 'user_id'))
    campaign_id: Mapped[str] = mapped_column(String(36))
    user_id: Mapped[str] = mapped_column(String(36))
    consent: Mapped[str] = mapped_column(String(20), default='pending')
    coached_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ConsentRecord(Owned, Base):
    __tablename__ = 'consent_records'
    __table_args__ = (owned_key('consent_records'), link('assignment_id', 'assignments'))
    assignment_id: Mapped[str] = mapped_column(String(36))
    decision: Mapped[str] = mapped_column(String(20))
    notice_version: Mapped[str] = mapped_column(String(20), default='consent-v1')


class Exercise(Owned, Base):
    __tablename__ = 'exercises'
    __table_args__ = (owned_key('exercises'), link('assignment_id', 'assignments'), UniqueConstraint('assignment_id', 'phase'))
    assignment_id: Mapped[str] = mapped_column(String(36))
    phase: Mapped[str] = mapped_column(String(20))
    language: Mapped[str] = mapped_column(String(12))
    status: Mapped[str] = mapped_column(String(20), default='active')
    deadline: Mapped[object] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    rubric: Mapped[str] = mapped_column(String(30), default='training-v1')
    result: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class ActionEvent(Owned, Base):
    __tablename__ = 'action_events'
    __table_args__ = (owned_key('action_events'), link('exercise_id', 'exercises'), link('scenario_id', 'scenarios'), UniqueConstraint('exercise_id', 'request_id'))
    exercise_id: Mapped[str] = mapped_column(String(36))
    scenario_id: Mapped[str] = mapped_column(String(36))
    action: Mapped[str] = mapped_column(String(40))
    request_id: Mapped[str] = mapped_column(String(36))


class ScenarioLabelReview(Owned, Base):
    __tablename__ = 'scenario_label_reviews'
    __table_args__ = (owned_key('scenario_label_reviews'), link('scenario_id', 'scenarios'), link('reviewer_id', 'users'),
                      UniqueConstraint('organization_id', 'scenario_id', 'language'))
    scenario_id: Mapped[str] = mapped_column(String(36))
    reviewer_id: Mapped[str] = mapped_column(String(36))
    family_id: Mapped[str] = mapped_column(String(36))
    scenario_version: Mapped[int] = mapped_column(Integer)
    language: Mapped[str] = mapped_column(String(12))
    label: Mapped[str] = mapped_column(String(20))
    input_digest: Mapped[str] = mapped_column(String(64))
    version_digest: Mapped[str] = mapped_column(String(64))
    notice_version: Mapped[str] = mapped_column(String(40), default='detector-review-v1')


class DetectorPrediction(Owned, Base):
    __tablename__ = 'detector_predictions'
    __table_args__ = (owned_key('detector_predictions'), link('exercise_id', 'exercises'), link('assignment_id', 'assignments'),
                      link('scenario_id', 'scenarios'), UniqueConstraint('organization_id', 'exercise_id', 'scenario_id', 'model_version'))
    exercise_id: Mapped[str] = mapped_column(String(36))
    assignment_id: Mapped[str] = mapped_column(String(36))
    scenario_id: Mapped[str] = mapped_column(String(36))
    language: Mapped[str] = mapped_column(String(12))
    phase: Mapped[str] = mapped_column(String(20))
    model_version: Mapped[str] = mapped_column(String(80))
    model_digest: Mapped[str] = mapped_column(String(64))
    threshold: Mapped[float] = mapped_column(Float)
    input_digest: Mapped[str] = mapped_column(String(64))
    predicted_label: Mapped[str] = mapped_column(String(20))
    model_score: Mapped[float] = mapped_column(Float)
    rules_version: Mapped[str] = mapped_column(String(40))
    rules_label: Mapped[str] = mapped_column(String(20))
    rules_signals: Mapped[list] = mapped_column(JSON)
    ground_truth: Mapped[dict] = mapped_column(JSON)


class DetectorEvaluation(Owned, Base):
    __tablename__ = 'detector_evaluations'
    __table_args__ = (owned_key('detector_evaluations'), UniqueConstraint('organization_id', 'kind', 'model_digest', 'dataset_digest'))
    kind: Mapped[str] = mapped_column(String(20))
    model_version: Mapped[str] = mapped_column(String(80))
    model_digest: Mapped[str] = mapped_column(String(64))
    threshold: Mapped[float] = mapped_column(Float)
    dataset_version: Mapped[str] = mapped_column(String(80))
    dataset_digest: Mapped[str] = mapped_column(String(64))
    provenance: Mapped[dict] = mapped_column(JSON)
    counts: Mapped[dict] = mapped_column(JSON)
    metrics: Mapped[dict] = mapped_column(JSON)
    limitations: Mapped[list] = mapped_column(JSON)


class AuditEvent(Owned, Base):
    __tablename__ = 'audit_events'
    actor_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    action: Mapped[str] = mapped_column(String(100))
    subject_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    details: Mapped[dict] = mapped_column(JSON, default=dict)


class AISettings(Owned, Base):
    __tablename__ = 'ai_settings'
    __table_args__ = (UniqueConstraint('organization_id'),)
    enabled: Mapped[bool] = mapped_column(default=False)
    provider: Mapped[str] = mapped_column(String(20), default='openrouter')
    model: Mapped[str] = mapped_column(String(160), default='')
    encrypted_key: Mapped[str | None] = mapped_column(Text, nullable=True)
    daily_limit: Mapped[int] = mapped_column(default=50)
    input_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    output_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    price_version: Mapped[int] = mapped_column(default=1)


class AIRequest(Owned, Base):
    __tablename__ = 'ai_requests'
    __table_args__ = (link('campaign_id', 'campaigns'),)
    campaign_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    kind: Mapped[str] = mapped_column(String(30))
    model: Mapped[str] = mapped_column(String(160))
    status: Mapped[str] = mapped_column(String(30), default='reserved')
    latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    input_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    output_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cost_usd: Mapped[float | None] = mapped_column(Float, nullable=True)
    cost_basis: Mapped[str] = mapped_column(String(30), default='unknown')
    price_snapshot: Mapped[dict] = mapped_column(JSON, default=dict)
