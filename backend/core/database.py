"""Database transactions shared by HTTP requests and local maintenance."""
import os
from datetime import datetime, timezone
from uuid import uuid4

from dotenv import load_dotenv
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv(Path(__file__).resolve().parents[1] / '.env', override=False)
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+psycopg://phishyou@localhost/phishyou')
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def uid():
    return str(uuid4())


def now():
    return datetime.now(timezone.utc)


def aware(value):
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


def get_db():
    """Declare with function scope so commit failures precede response headers."""
    with SessionLocal() as db:
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
