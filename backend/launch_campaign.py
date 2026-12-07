#!/usr/bin/env python3
"""Launch a campaign from review status."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / '.local.env', override=True)

from sqlalchemy import select
from core.database import SessionLocal
from models import Campaign, User

def launch_campaign():
    with SessionLocal.begin() as db:
        # Get campaign in review or approved
        campaign = db.scalar(
            select(Campaign)
            .where(Campaign.status.in_(['in_review', 'approved']))
            .order_by(Campaign.created_at.desc())
        )
        
        if not campaign:
            print("❌ No campaign found in review or approved status")
            return False
        
        print(f"Campaign: {campaign.name} (ID: {campaign.id})")
        print(f"Status: {campaign.status}")
        
        # Get admin user
        admin = db.scalar(select(User).where(User.role == 'admin', User.active == True))
        if not admin:
            print("❌ No admin user found")
            return False
        
        print(f"Approving as: {admin.email}")
        
        # Update campaign
        campaign.status = 'approved'
        campaign.approved_by = admin.id
        db.flush()
        
        # Start campaign
        campaign.status = 'running'
        db.commit()
        
        print("\n" + "="*60)
        print("✅ CAMPAIGN APPROVED AND STARTED!")
        print("="*60)
        print(f"Status: {campaign.status}")
        print(f"Due: {campaign.due_at}")
        print(f"Participants will now receive emails")
        print("="*60)
        
        return True

if __name__ == "__main__":
    try:
        success = launch_campaign()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
