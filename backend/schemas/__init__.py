"""Bounded API contracts; no client-controlled scores, roles, or timestamps."""
from datetime import datetime
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Role = Literal['admin', 'trainer', 'auditor', 'participant']
Language = Literal['en', 'ur']


class Input(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)


class LoginIn(Input):
    organization: str = Field(min_length=1, max_length=80)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=256)


class PasswordIn(Input):
    current_password: str = Field(min_length=1, max_length=256)
    new_password: str = Field(min_length=12, max_length=256)


class UserIn(Input):
    name: str = Field(min_length=1, max_length=160)
    email: str = Field(pattern=r'^[^\s@]+@[^\s@]+\.[^\s@]+$', max_length=254)
    role: Role
    department_id: UUID | None = None


class UserUpdate(Input):
    role: Role
    active: bool
    department_id: UUID | None = None


class OrganizationIn(Input):
    name: str = Field(min_length=1, max_length=160)
    retention_days: int = Field(180, ge=1, le=3650)
    audit_retention_days: int = Field(365, ge=1, le=3650)


class DepartmentIn(Input):
    name: str = Field(min_length=1, max_length=120)


class PolicyIn(Input):
    title: str = Field(min_length=1, max_length=160)
    source: str = Field(min_length=1, max_length=300)
    section: str = Field(min_length=1, max_length=120)
    text: str = Field(min_length=10, max_length=12000)


class MessageIn(Input):
    subject: str = Field(min_length=1, max_length=160)
    sender: str = Field(min_length=1, max_length=160)
    body: str = Field(min_length=10, max_length=3000)
    attachment: str = Field(min_length=1, max_length=2000)
    verification: str = Field(min_length=1, max_length=1000)
    replies: list[str] = Field(min_length=1, max_length=3)
    debrief: str = Field(min_length=10, max_length=3000)
    lesson: str = Field(min_length=10, max_length=3000)

    @field_validator('replies')
    @classmethod
    def bounded_replies(cls, value):
        if any(not v.strip() or len(v) > 1000 for v in value):
            raise ValueError('Replies must contain 1–1000 characters.')
        return value


class Forms(Input):
    baseline: MessageIn
    followup: MessageIn


class Variants(Input):
    en: Forms
    ur: Forms


class ScenarioIn(Input):
    title: str = Field(min_length=1, max_length=160)
    objective: str = Field(min_length=1, max_length=120)
    difficulty: Literal['introductory', 'standard', 'advanced'] = 'standard'
    suspicious: bool
    verification_required: bool = True
    policy_id: UUID | None = None
    variants: Variants

    @model_validator(mode='after')
    def equivalent_actions(self):
        for phase in ('baseline', 'followup'):
            if len(getattr(self.variants.en, phase).replies) != len(getattr(self.variants.ur, phase).replies):
                raise ValueError('Both languages must contain equivalent reply steps.')
        return self


class TransitionIn(Input):
    action: Literal['submit', 'approve', 'revise', 'archive', 'start', 'complete', 'cancel']


class CampaignIn(Input):
    name: str = Field(min_length=1, max_length=160)
    scenario_ids: list[UUID] = Field(min_length=2, max_length=12)
    participant_ids: list[UUID] = Field(min_length=1, max_length=200)
    due_at: datetime
    authorized: bool

    @field_validator('due_at')
    @classmethod
    def timezone_required(cls, value):
        if value.tzinfo is None:
            raise ValueError('An explicit timezone is required.')
        return value


class AuthorizationIn(Input):
    authorized: bool = Field(strict=True)


class ConsentIn(Input):
    decision: Literal['granted', 'refused', 'withdrawn']


class StartIn(Input):
    phase: Literal['baseline', 'followup'] = 'baseline'
    language: Language = 'en'


class ActionIn(Input):
    scenario_id: UUID
    request_id: UUID
    action: Literal['inspect', 'attachment', 'reply', 'verify', 'report', 'legitimate']


class DetectorReviewIn(Input):
    language: Language
    label: Literal['suspicious', 'legitimate']
    confirmed: bool = Field(strict=True)


class DetectorBatchIn(Input):
    limit: int = Field(default=20, ge=1, le=20, strict=True)


class DetectorAnalyzeIn(Input):
    pass


class AIConfigIn(Input):
    enabled: bool = False
    provider: Literal['openrouter', 'qwen'] = 'openrouter'
    model: str = Field(default='', max_length=160)
    api_key: str | None = Field(default=None, max_length=512)
    daily_limit: int = Field(default=50, ge=1, le=1000)
    input_price: float | None = Field(default=None, ge=0, le=1000, allow_inf_nan=False)
    output_price: float | None = Field(default=None, ge=0, le=1000, allow_inf_nan=False)


class DraftIn(Input):
    objective: str = Field(min_length=5, max_length=500)
    training_text: str = Field(min_length=10, max_length=3000)
    language: Language = 'en'
    campaign_id: UUID | None = None


class DraftResult(Input):
    subject: str = Field(min_length=1, max_length=160)
    body: str = Field(min_length=10, max_length=3000)
    lesson: str = Field(min_length=10, max_length=3000)
