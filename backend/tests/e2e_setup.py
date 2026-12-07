"""Explicit repeatable browser fixtures; refuses every non-test database."""
import os
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sqlalchemy import delete, select
from sqlalchemy.engine import make_url
from core.database import Base, SessionLocal, engine
from core.security import hasher
from models import Organization, User
from services.seed import seed_organization

if make_url(os.environ.get('DATABASE_URL', '')).database != 'phishyou_test':
    raise RuntimeError('Browser fixtures are restricted to phishyou_test.')

with SessionLocal.begin() as db:
    org_ids = list(db.scalars(select(Organization.id).where(Organization.slug.in_(['e2e-alpha', 'e2e-beta', 'e2e-auth']))))
    for table in reversed(Base.metadata.sorted_tables):
        if 'organization_id' in table.c:
            db.execute(delete(table).where(table.c.organization_id.in_(org_ids)))
    db.execute(delete(Organization).where(Organization.id.in_(org_ids)))
    password_hash = hasher.hash('Browser-fixture-password-42!')
    for slug in ('e2e-alpha', 'e2e-beta', 'e2e-auth'):
        org = seed_organization(db, slug, f'Browser fixture — {slug}', emit=lambda _: None)
        for user in db.scalars(select(User).where(User.organization_id == org.id)):
            user.password_hash = password_hash
            user.must_change_password = True
print('Isolated browser fixtures ready. No completed training results were seeded.')
engine.dispose()
