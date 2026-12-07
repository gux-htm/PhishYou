"""AI configuration model."""
from sqlalchemy import Column, String, Boolean, Integer, JSON
from core.database import Base

class AIConfig(Base):
    __tablename__ = 'ai_settings'
    
    id = Column(String, primary_key=True, default="default")
    enabled = Column(Boolean, default=False)
    provider = Column(String, default="openai")
    model = Column(String, default="gpt-4")
    daily_limit = Column(Integer, default=100)
    input_price = Column(Integer, nullable=True)
    output_price = Column(Integer, nullable=True)
    api_key_hash = Column(String, nullable=True)
    config_data = Column(JSON, default={})

class AIRequest(Base):
    __tablename__ = 'ai_requests'
    
    id = Column(String, primary_key=True)
    kind = Column(String)  # 'email_generation', 'analysis'
    model = Column(String)
    status = Column(String)  # 'success', 'failed', 'pending'
    latency_ms = Column(Integer, nullable=True)
    input_tokens = Column(Integer, nullable=True)
    output_tokens = Column(Integer, nullable=True)
    cost_usd = Column(Integer, nullable=True)
    cost_basis = Column(String)
    created_at = Column(String)
