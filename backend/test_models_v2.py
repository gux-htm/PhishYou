"""
Test script to verify enhanced PhishYou models v2.

This script creates sample data for all core models:
- Organization
- User
- Campaign
- Target

Run this to verify your database models are working correctly.
"""
import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

# Load environment from .local.env (for database password)
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / '.local.env', override=True)

# Construct DATABASE_URL with password from environment
POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD', '')
TEST_DATABASE_URL = f"postgresql+psycopg://phishyou:{POSTGRES_PASSWORD}@localhost/phishyou"

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from core.database import Base

# Create engine with correct password
engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
from models_v2 import (
    Organization,
    User,
    UserRole,
    Campaign,
    CampaignStatus,
    PersistenceTier,
    Target,
    CampaignTarget,
    Persona,
    Message,
    MessagePlatform,
    MessageDirection,
    CampaignAnalytics,
    ConsentRecord,
)

# Engine is already created above with proper password
# (see line ~30)

def create_tables():
    """Create all tables."""
    print("\n🔧 Creating database tables...")
    Base.metadata.create_all(engine)
    print("✅ Tables created successfully!")

def test_create_organization():
    """Test creating an organization."""
    print("\n📋 Testing Organization model...")
    
    with Session(engine) as session:
        org = Organization(
            name="Test Enterprise Corp",
            slug="test-enterprise",
            is_fictional=True,
            description="Test organization for PhishYou enterprise demo",
            retention_days=180,
            contact_email="admin@testenterprise.com"
        )
        session.add(org)
        session.commit()
        session.refresh(org)
        
        print(f"✅ Created organization: {org.name}")
        print(f"   ID: {org.id}")
        print(f"   Slug: {org.slug}")
        print(f"   Created: {org.created_at}")
        
        return org.id

def test_create_user(org_id: str):
    """Test creating a user."""
    print("\n👤 Testing User model...")
    
    with Session(engine) as session:
        user = User(
            organization_id=org_id,
            email="trainer@testenterprise.com",
            password_hash="$2b$12$hashed_password_placeholder",  # In real app, use bcrypt
            full_name="Jane Trainer",
            role=UserRole.TRAINER,
            is_active=True,
            is_email_verified=True
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        
        print(f"✅ Created user: {user.email}")
        print(f"   ID: {user.id}")
        print(f"   Role: {user.role.value}")
        print(f"   Active: {user.is_active}")
        print(f"   Permissions: create_campaigns = {user.has_permission('create_campaigns')}")
        
        return user.id

def test_create_campaign(org_id: str, creator_id: str):
    """Test creating a campaign."""
    print("\n🎯 Testing Campaign model...")
    
    with Session(engine) as session:
        campaign = Campaign(
            organization_id=org_id,
            creator_id=creator_id,
            name="Q1 Security Awareness Campaign",
            description="Test campaign to evaluate employee phishing awareness",
            status=CampaignStatus.DRAFT,
            tier=PersistenceTier.B,
            personas=["ceo_persona_id", "it_support_persona_id"],
            trigger_config={
                "active_triggers": ["urgency", "authority", "fear"],
                "intensity": 0.7
            },
            platform_config={
                "email": {"enabled": True},
                "whatsapp": {"enabled": True},
                "sms": {"enabled": False}
            },
            target_count=0
        )
        session.add(campaign)
        session.commit()
        session.refresh(campaign)
        
        print(f"✅ Created campaign: {campaign.name}")
        print(f"   ID: {campaign.id}")
        print(f"   Status: {campaign.status.value}")
        print(f"   Tier: {campaign.tier.value}")
        print(f"   Personas: {len(campaign.personas)}")
        print(f"   Created: {campaign.created_at}")
        
        return campaign.id

def test_create_target(org_id: str):
    """Test creating a target."""
    print("\n🎭 Testing Target model...")
    
    with Session(engine) as session:
        target = Target(
            organization_id=org_id,
            email="employee1@testenterprise.com",
            phone="+1-555-0123",
            full_name="John Employee",
            department="Finance",
            role="Accountant",
            consent_given=False,
            vulnerability_score=0.5,
            psychological_profile={
                "response_time_avg": 120,
                "click_rate": 0.3,
                "report_rate": 0.1
            }
        )
        session.add(target)
        session.commit()
        session.refresh(target)
        
        print(f"✅ Created target: {target.email}")
        print(f"   ID: {target.id}")
        print(f"   Department: {target.department}")
        print(f"   Vulnerability Score: {target.vulnerability_score}")
        
        return target.id

def test_create_campaign_target(campaign_id: str, target_id: str):
    """Test creating campaign-target assignment."""
    print("\n🔗 Testing CampaignTarget join model...")
    
    with Session(engine) as session:
        campaign_target = CampaignTarget(
            campaign_id=campaign_id,
            target_id=target_id,
            status="pending",
            resistance_score=0.0,
            messages_sent=0,
            messages_received=0,
            clicks=0
        )
        session.add(campaign_target)
        session.commit()
        session.refresh(campaign_target)
        
        print(f"✅ Created campaign-target assignment")
        print(f"   ID: {campaign_target.id}")
        print(f"   Status: {campaign_target.status}")
        print(f"   Assigned: {campaign_target.assigned_at}")
        
        return campaign_target.id

def test_create_persona(org_id: str):
    """Test creating a persona."""
    print("\n🤖 Testing Persona model...")
    
    with Session(engine) as session:
        persona = Persona(
            organization_id=org_id,
            name="CEO Michael Harrison",
            role="CEO",
            description="Urgent, authoritative CEO persona for executive impersonation attacks",
            system_prompt="""You are Michael Harrison, CEO of the company. You are professional, 
            direct, and expect immediate action. Use authority and urgency in your communication.
            Keep messages brief and businesslike.""",
            tone="urgent",
            language="en",
            urgency_level=0.9,
            authority_level=0.95,
            persistence_level=0.7,
            preferred_triggers=["urgency", "authority", "fear"],
            communication_style={
                "formality": "high",
                "sentence_length": "short",
                "use_imperatives": True
            },
            is_active=True
        )
        session.add(persona)
        session.commit()
        session.refresh(persona)
        
        print(f"✅ Created persona: {persona.name}")
        print(f"   ID: {persona.id}")
        print(f"   Role: {persona.role}")
        print(f"   Urgency Level: {persona.urgency_level}")
        print(f"   Authority Level: {persona.authority_level}")
        
        return persona.id

def test_create_message(campaign_id: str, target_id: str):
    """Test creating a message."""
    print("\n💬 Testing Message model...")
    
    with Session(engine) as session:
        message = Message(
            campaign_id=campaign_id,
            target_id=target_id,
            platform=MessagePlatform.EMAIL,
            direction=MessageDirection.OUTBOUND,
            subject="URGENT: Wire Transfer Authorization Required",
            content="""Hi John,

I need you to authorize a wire transfer of $45,000 to our new vendor immediately. 
This is time-sensitive for a critical project.

Please confirm by replying to this email within the next hour.

Best regards,
Michael Harrison
CEO""",
            persona_used="CEO Michael Harrison",
            triggers_used=["urgency", "authority"],
            delivered=True,
            read=False,
            clicked=False,
            metadata={
                "from_email": "m.harrison@testenterprise.com",
                "to_email": "employee1@testenterprise.com",
                "smtp_id": "msg_abc123"
            }
        )
        session.add(message)
        session.commit()
        session.refresh(message)
        
        print(f"✅ Created message")
        print(f"   ID: {message.id}")
        print(f"   Platform: {message.platform.value}")
        print(f"   Direction: {message.direction.value}")
        print(f"   Delivered: {message.delivered}")
        print(f"   Created: {message.created_at}")
        
        return message.id

def test_create_analytics(campaign_id: str):
    """Test creating campaign analytics."""
    print("\n📊 Testing CampaignAnalytics model...")
    
    with Session(engine) as session:
        analytics = CampaignAnalytics(
            campaign_id=campaign_id,
            total_targets=1,
            total_messages=1,
            average_resistance=0.0,
            platform_stats={
                "email": {"sent": 1, "delivered": 1, "opened": 0, "clicked": 0},
                "whatsapp": {"sent": 0, "delivered": 0, "replied": 0},
                "sms": {"sent": 0, "delivered": 0}
            },
            trigger_effectiveness={
                "urgency": {"used": 1, "successful": 0, "rate": 0.0},
                "authority": {"used": 1, "successful": 0, "rate": 0.0}
            },
            timeline_data=[]
        )
        session.add(analytics)
        session.commit()
        session.refresh(analytics)
        
        print(f"✅ Created campaign analytics")
        print(f"   ID: {analytics.id}")
        print(f"   Total Targets: {analytics.total_targets}")
        print(f"   Total Messages: {analytics.total_messages}")
        
        return analytics.id

def test_relationships():
    """Test that relationships work."""
    print("\n🔗 Testing model relationships...")
    
    with Session(engine) as session:
        # Query organization with relationships
        org = session.query(Organization).filter_by(slug="test-enterprise").first()
        
        print(f"✅ Organization: {org.name}")
        print(f"   Users: {len(org.users)}")
        print(f"   Campaigns: {len(org.campaigns)}")
        print(f"   Targets: {len(org.targets)}")
        print(f"   Personas: {len(org.personas)}")
        
        # Query campaign with relationships
        campaign = session.query(Campaign).first()
        print(f"\n✅ Campaign: {campaign.name}")
        print(f"   Creator: {campaign.creator.email if campaign.creator else 'None'}")
        print(f"   Targets: {len(campaign.targets)}")
        print(f"   Messages: {len(campaign.messages)}")
        print(f"   Analytics: {'Yes' if campaign.analytics else 'No'}")

def cleanup_test_data():
    """Remove test data."""
    print("\n🧹 Cleaning up test data...")
    
    with Session(engine) as session:
        # Delete test organization (cascade will delete all related records)
        org = session.query(Organization).filter_by(slug="test-enterprise").first()
        if org:
            session.delete(org)
            session.commit()
            print("✅ Test data cleaned up")
        else:
            print("ℹ️  No test data to clean up")

def main():
    """Run all tests."""
    print("=" * 80)
    print("🧪 PhishYou Enhanced Models v2 - Verification Test")
    print("=" * 80)
    
    try:
        # Create tables
        create_tables()
        
        # Test each model
        org_id = test_create_organization()
        user_id = test_create_user(org_id)
        campaign_id = test_create_campaign(org_id, user_id)
        target_id = test_create_target(org_id)
        campaign_target_id = test_create_campaign_target(campaign_id, target_id)
        persona_id = test_create_persona(org_id)
        message_id = test_create_message(campaign_id, target_id)
        analytics_id = test_create_analytics(campaign_id)
        
        # Test relationships
        test_relationships()
        
        print("\n" + "=" * 80)
        print("✅ ALL TESTS PASSED!")
        print("=" * 80)
        print("\n📊 Summary:")
        print(f"   ✅ Organization created (ID: {org_id[:8]}...)")
        print(f"   ✅ User created (ID: {user_id[:8]}...)")
        print(f"   ✅ Campaign created (ID: {campaign_id[:8]}...)")
        print(f"   ✅ Target created (ID: {target_id[:8]}...)")
        print(f"   ✅ Campaign-Target assignment created")
        print(f"   ✅ Persona created (ID: {persona_id[:8]}...)")
        print(f"   ✅ Message created (ID: {message_id[:8]}...)")
        print(f"   ✅ Analytics created (ID: {analytics_id[:8]}...)")
        print(f"   ✅ Relationships verified")
        
        print("\n🎉 Your enhanced PhishYou models are working correctly!")
        print("\n📝 Next steps:")
        print("   1. Implement authentication system (JWT, password hashing)")
        print("   2. Create API endpoints for CRUD operations")
        print("   3. Integrate OpenAI for LLM conversations")
        print("   4. Add email delivery service (SendGrid)")
        print("   5. Build campaign orchestrator")
        
        # Check for automatic cleanup (set by automation script)
        import os
        auto_cleanup = os.getenv('PHISHYOU_AUTO_CLEANUP', 'no').lower()
        
        if auto_cleanup == 'yes':
            print("\n🧹 Auto-cleanup enabled...")
            cleanup_test_data()
        else:
            # Ask if user wants to keep or clean up test data
            print("\n⚠️  Test data is in your database.")
            response = input("Do you want to clean up test data? (y/n): ").lower().strip()
            if response == 'y':
                cleanup_test_data()
            else:
                print("ℹ️  Test data kept in database for inspection.")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
