#!/usr/bin/env python3
"""Create a demo campaign for testing."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / '.local.env', override=True)

from sqlalchemy import select
from core.database import SessionLocal
from models import Organization, Campaign, CampaignItem, Assignment, User, Scenario
from datetime import datetime, timedelta

def create_demo_campaign():
    with SessionLocal.begin() as db:
        # Get organization
        org = db.scalar(select(Organization).where(Organization.slug == 'demo-alpha'))
        if not org:
            print("❌ Organization 'demo-alpha' not found")
            return False
        
        print(f"Organization: {org.name}")
        
        # Get approved scenarios (need at least 2)
        scenarios = list(db.scalars(
            select(Scenario)
            .where(Scenario.status == 'approved')
            .limit(5)
        ))
        
        if len(scenarios) < 2:
            print(f"❌ Need at least 2 approved scenarios, found {len(scenarios)}")
            print("   Go to http://localhost:8000/scenarios and approve some scenarios first")
            return False
        
        print(f"✅ Found {len(scenarios)} approved scenarios")
        
        # Get admin user for author
        admin = db.scalar(select(User).where(User.role == 'admin', User.active == True))
        if not admin:
            print("❌ No admin user found")
            return False
        print(f"Using admin: {admin.email} as campaign author")
        
        # Get participants
        participants = list(db.scalars(
            select(User)
            .where(User.role == 'participant', User.active == True)
            .limit(3)
        ))
        
        if not participants:
            print("❌ No active participants found")
            return False
        
        print(f"✅ Found {len(participants)} participants")
        
        # Create campaign
        campaign = Campaign(
            organization_id=org.id,
            author_id=admin.id,
            name="FYP Demo Campaign",
            due_at=datetime.now() + timedelta(days=7),
            status='draft',
            authorized=False
        )
        db.add(campaign)
        db.flush()
        print(f"✅ Campaign created: {campaign.id}")
        
        # Add scenarios
        for i, scenario in enumerate(scenarios[:2]):
            db.add(CampaignItem(
                organization_id=org.id,
                campaign_id=campaign.id,
                scenario_id=scenario.id,
                position=i
            ))
        print(f"✅ Added {len(scenarios[:2])} scenarios to campaign")
        
        # Add participants
        for user in participants:
            db.add(Assignment(
                organization_id=org.id,
                campaign_id=campaign.id,
                user_id=user.id,
                consent='pending'
            ))
        print(f"✅ Added {len(participants)} participants to campaign")
        
        db.commit()
        
        print("\n" + "="*60)
        print("✅ CAMPAIGN CREATED SUCCESSFULLY!")
        print("="*60)
        print(f"\nCampaign ID: {campaign.id}")
        print(f"Name: {campaign.name}")
        print(f"Status: {campaign.status}")
        print(f"Participants: {len(participants)}")
        print(f"\nNext steps:")
        print(f"1. Go to: http://localhost:8000/campaigns/{campaign.id}")
        print(f"2. Click 'Submit' to submit for approval")
        print(f"3. Another admin must approve")
        print(f"4. Then click 'Launch' to start the campaign")
        print("="*60)
        
        return True

if __name__ == "__main__":
    try:
        success = create_demo_campaign()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
