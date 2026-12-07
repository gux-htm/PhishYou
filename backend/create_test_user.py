#!/usr/bin/env python3
"""Create a test user with known credentials."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / '.local.env', override=True)

from sqlalchemy import select
from core.database import SessionLocal
from core.security import hasher
from models import User, Organization

def create_test_user():
    """Create a test admin user with password 'password123'"""
    
    email = "test@phishyou.com"
    password = "password123"
    
    with SessionLocal.begin() as db:
        # Get first organization (demo-alpha)
        org = db.scalar(select(Organization).order_by(Organization.id).limit(1))
        
        if not org:
            print("❌ No organization found. Run: docker compose exec app python manage.py seed-demo")
            return False
        
        # Check if user already exists
        existing = db.scalar(select(User).where(User.email == email))
        if existing:
            # Update password
            existing.password_hash = hasher.hash(password)
            existing.active = True
            print(f"✅ Updated existing user:")
        else:
            # Create new user
            user = User(
                organization_id=org.id,
                name="Test Admin",
                email=email,
                role="admin",
                password_hash=hasher.hash(password),
                active=True
            )
            db.add(user)
            print(f"✅ Created new user:")
        
        db.flush()
    
    print(f"""
╔═══════════════════════════════════════════════════════════╗
║                  TEST USER CREDENTIALS                    ║
╚═══════════════════════════════════════════════════════════╝

  Email:        {email}
  Password:     {password}
  Role:         admin
  Organization: {org.slug}

Login at: http://localhost:8000

""")
    return True

if __name__ == "__main__":
    try:
        success = create_test_user()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
