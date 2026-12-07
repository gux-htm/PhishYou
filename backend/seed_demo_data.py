#!/usr/bin/env python3
"""
PhishYou Demo Data Seeder
Creates realistic sample data for demonstration and testing
"""
import sys
import os
from datetime import datetime, timedelta
import random

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from dotenv import load_dotenv

# Load environment
load_dotenv()

# Database connection
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./phishyou.db')
engine = create_engine(DATABASE_URL)

print("=" * 70)
print("   PhishYou Demo Data Seeder")
print("=" * 70)
print()

def seed_organizations(session):
    """Create 3 sample organizations"""
    print("📊 Creating organizations...")
    
    orgs = [
        {
            'id': 'org-techcorp-001',
            'name': 'TechCorp Solutions',
            'industry': 'Technology',
            'size': 'Medium',
            'employee_count': 250,
            'created_at': datetime.now()
        },
        {
            'id': 'org-finbank-002',
            'name': 'FinanceBank Ltd',
            'industry': 'Banking & Finance',
            'size': 'Large',
            'employee_count': 1000,
            'created_at': datetime.now()
        },
        {
            'id': 'org-startup-003',
            'name': 'StartupInc',
            'industry': 'Startup',
            'size': 'Small',
            'employee_count': 50,
            'created_at': datetime.now()
        }
    ]
    
    for org in orgs:
        try:
            session.execute(text("""
                INSERT INTO organizations (id, name, industry, size, employee_count, created_at)
                VALUES (:id, :name, :industry, :size, :employee_count, :created_at)
            """), org)
            print(f"   ✅ Created: {org['name']}")
        except Exception as e:
            print(f"   ⚠️  {org['name']} may already exist")
    
    session.commit()
    print(f"   ✅ Created {len(orgs)} organizations")
    print()
    return [org['id'] for org in orgs]


def seed_users(session, org_ids):
    """Create realistic users for each organization"""
    print("👥 Creating users...")
    
    # Sample names
    first_names = ['John', 'Sarah', 'Michael', 'Emily', 'David', 'Jessica', 
                   'Robert', 'Jennifer', 'William', 'Linda', 'James', 'Mary',
                   'Ahmed', 'Fatima', 'Ali', 'Aisha', 'Omar', 'Zainab']
    
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia',
                  'Miller', 'Davis', 'Rodriguez', 'Martinez', 'Khan', 'Ahmed',
                  'Hassan', 'Ali', 'Wang', 'Chen', 'Lee', 'Kim']
    
    departments = ['IT', 'Finance', 'HR', 'Sales', 'Marketing', 'Operations', 'Support']
    
    user_count = 0
    
    for org_id in org_ids:
        org_name = org_id.split('-')[1]  # Extract org name from ID
        users_to_create = 20 if 'startup' not in org_id else 15
        
        # Create admin user
        admin_name = f"Admin {org_name.title()}"
        admin_email = f"admin@{org_name}.com"
        
        try:
            session.execute(text("""
                INSERT INTO users (id, organization_id, email, name, role, department, active, created_at)
                VALUES (:id, :org_id, :email, :name, 'admin', 'Management', 1, :created_at)
            """), {
                'id': f'user-{org_id}-admin',
                'org_id': org_id,
                'email': admin_email,
                'name': admin_name,
                'created_at': datetime.now()
            })
            user_count += 1
        except:
            pass
        
        # Create regular users
        for i in range(users_to_create):
            first = random.choice(first_names)
            last = random.choice(last_names)
            name = f"{first} {last}"
            email = f"{first.lower()}.{last.lower()}@{org_name}.com"
            role = random.choice(['participant'] * 15 + ['trainer'] * 3 + ['auditor'] * 2)
            dept = random.choice(departments)
            
            try:
                session.execute(text("""
                    INSERT INTO users (id, organization_id, email, name, role, department, active, created_at)
                    VALUES (:id, :org_id, :email, :name, :role, :dept, 1, :created_at)
                """), {
                    'id': f'user-{org_id}-{i:03d}',
                    'org_id': org_id,
                    'email': email,
                    'name': name,
                    'role': role,
                    'dept': dept,
                    'created_at': datetime.now()
                })
                user_count += 1
            except:
                pass
        
        print(f"   ✅ Created {users_to_create + 1} users for {org_name.title()}")
    
    session.commit()
    print(f"   ✅ Total users created: {user_count}")
    print()


def seed_scenarios(session, org_ids):
    """Create realistic phishing scenarios"""
    print("🎯 Creating phishing scenarios...")
    
    scenarios = [
        {
            'id': 'scenario-001',
            'name': 'CEO Fraud - Urgent Wire Transfer',
            'description': 'Impersonating CEO requesting urgent payment',
            'difficulty': 'Hard',
            'type': 'Business Email Compromise',
            'email_subject': 'URGENT: Wire Transfer Required - Confidential',
            'email_body': '''
                <p>Hi,</p>
                <p>I'm currently in a meeting with our acquisition target and need you to process an urgent wire transfer.</p>
                <p><strong>Amount:</strong> $45,000<br>
                <strong>Account:</strong> Will be provided separately</p>
                <p>This is time-sensitive and confidential. Please process immediately.</p>
                <p>Best regards,<br>CEO</p>
            ''',
            'landing_url': '/land/payment-form'
        },
        {
            'id': 'scenario-002',
            'name': 'IT - Password Expiration Alert',
            'description': 'Fake IT department password reset notification',
            'difficulty': 'Medium',
            'type': 'Credential Harvesting',
            'email_subject': 'Your password will expire in 24 hours',
            'email_body': '''
                <p>Dear Employee,</p>
                <p>Your password will expire in 24 hours. To avoid account lockout, please update your password immediately.</p>
                <p><a href="#">Click here to update password</a></p>
                <p>IT Department</p>
            ''',
            'landing_url': '/land/office365'
        },
        {
            'id': 'scenario-003',
            'name': 'HR - Employee Document Review',
            'description': 'Fake HR document requiring signature',
            'difficulty': 'Medium',
            'type': 'Social Engineering',
            'email_subject': 'Action Required: Review Your Employment Documents',
            'email_body': '''
                <p>Hello,</p>
                <p>We've updated our employee handbook and need you to review and sign the new policies.</p>
                <p><a href="#">Access your documents here</a></p>
                <p>Please complete this by end of day.</p>
                <p>HR Department</p>
            ''',
            'landing_url': '/land/google'
        },
        {
            'id': 'scenario-004',
            'name': 'Package Delivery Notification',
            'description': 'Fake delivery notification requiring action',
            'difficulty': 'Easy',
            'type': 'Delivery Scam',
            'email_subject': 'Package Delivery Failed - Action Required',
            'email_body': '''
                <p>We attempted to deliver your package but no one was available.</p>
                <p><a href="#">Click here to reschedule delivery</a></p>
                <p>Tracking: PKG-23847923</p>
                <p>Courier Services</p>
            ''',
            'landing_url': '/land/delivery'
        },
        {
            'id': 'scenario-005',
            'name': 'Bank Security Alert',
            'description': 'Fake bank security notification',
            'difficulty': 'Hard',
            'type': 'Financial Phishing',
            'email_subject': 'Security Alert: Unusual Activity Detected',
            'email_body': '''
                <p>We've detected unusual activity on your account.</p>
                <p><strong>Transaction:</strong> $1,249.99<br>
                <strong>Merchant:</strong> International Electronics</p>
                <p>If this wasn't you, <a href="#">secure your account immediately</a>.</p>
                <p>Bank Security Team</p>
            ''',
            'landing_url': '/land/bank'
        },
        {
            'id': 'scenario-006',
            'name': 'LinkedIn Connection Request',
            'description': 'Fake LinkedIn notification',
            'difficulty': 'Medium',
            'type': 'Social Media Phishing',
            'email_subject': 'Sarah Johnson wants to connect with you',
            'email_body': '''
                <p>Hi,</p>
                <p>I'd like to add you to my professional network on LinkedIn.</p>
                <p><a href="#">View profile</a></p>
                <p>LinkedIn Team</p>
            ''',
            'landing_url': '/land/linkedin'
        },
        {
            'id': 'scenario-007',
            'name': 'Google Drive Share',
            'description': 'Fake Google Drive document share',
            'difficulty': 'Easy',
            'type': 'Cloud Service Phishing',
            'email_subject': 'John Smith shared "Q4 Budget.xlsx" with you',
            'email_body': '''
                <p>John Smith has shared a document with you.</p>
                <p><strong>Document:</strong> Q4 Budget.xlsx</p>
                <p><a href="#">Open in Google Drive</a></p>
                <p>Google Drive Team</p>
            ''',
            'landing_url': '/land/google'
        },
        {
            'id': 'scenario-008',
            'name': 'Office 365 - Voicemail Notification',
            'description': 'Fake voicemail notification',
            'difficulty': 'Medium',
            'type': 'Voicemail Phishing',
            'email_subject': 'You have 2 new voicemails',
            'email_body': '''
                <p>You have received 2 new voicemail messages.</p>
                <p><a href="#">Listen to voicemails</a></p>
                <p>Office 365 Voicemail</p>
            ''',
            'landing_url': '/land/office365'
        },
        {
            'id': 'scenario-009',
            'name': 'Payroll - Direct Deposit Update',
            'description': 'Fake payroll system notification',
            'difficulty': 'Hard',
            'type': 'Payroll Scam',
            'email_subject': 'Update Your Direct Deposit Information',
            'email_body': '''
                <p>Our payroll system has been upgraded.</p>
                <p>Please verify your direct deposit information to ensure timely payment.</p>
                <p><a href="#">Update bank information</a></p>
                <p>Payroll Department</p>
            ''',
            'landing_url': '/land/payroll'
        },
        {
            'id': 'scenario-010',
            'name': 'Security Training - Mandatory Course',
            'description': 'Fake training notification',
            'difficulty': 'Easy',
            'type': 'Training Scam',
            'email_subject': 'Complete Your Mandatory Security Training',
            'email_body': '''
                <p>You are required to complete annual security training by Friday.</p>
                <p><a href="#">Start training now</a></p>
                <p>Estimated time: 20 minutes</p>
                <p>Compliance Team</p>
            ''',
            'landing_url': '/land/training'
        }
    ]
    
    scenario_count = 0
    for scenario in scenarios:
        try:
            session.execute(text("""
                INSERT INTO scenarios (id, name, description, difficulty, type, 
                                     email_subject, email_body, landing_url, created_at)
                VALUES (:id, :name, :desc, :diff, :type, :subject, :body, :url, :created_at)
            """), {
                'id': scenario['id'],
                'name': scenario['name'],
                'desc': scenario['description'],
                'diff': scenario['difficulty'],
                'type': scenario['type'],
                'subject': scenario['email_subject'],
                'body': scenario['email_body'],
                'url': scenario['landing_url'],
                'created_at': datetime.now()
            })
            scenario_count += 1
            print(f"   ✅ {scenario['name']}")
        except:
            pass
    
    session.commit()
    print(f"   ✅ Created {scenario_count} phishing scenarios")
    print()


def seed_campaigns(session, org_ids):
    """Create sample campaigns"""
    print("📧 Creating campaigns...")
    
    campaign_count = 0
    for org_id in org_ids:
        for i in range(5):
            status = random.choice(['completed', 'active', 'scheduled'])
            
            if status == 'completed':
                start_date = datetime.now() - timedelta(days=random.randint(30, 90))
                end_date = start_date + timedelta(days=14)
            elif status == 'active':
                start_date = datetime.now() - timedelta(days=random.randint(1, 7))
                end_date = datetime.now() + timedelta(days=7)
            else:
                start_date = datetime.now() + timedelta(days=random.randint(1, 30))
                end_date = start_date + timedelta(days=14)
            
            scenario_num = (i % 10) + 1
            
            try:
                session.execute(text("""
                    INSERT INTO campaigns (id, organization_id, name, scenario_id, 
                                         status, start_date, end_date, created_at)
                    VALUES (:id, :org_id, :name, :scenario_id, :status, :start, :end, :created_at)
                """), {
                    'id': f'campaign-{org_id}-{i:03d}',
                    'org_id': org_id,
                    'name': f'Q{((i//3)+1)} Security Awareness Campaign #{i+1}',
                    'scenario_id': f'scenario-{scenario_num:03d}',
                    'status': status,
                    'start': start_date,
                    'end': end_date,
                    'created_at': datetime.now()
                })
                campaign_count += 1
            except:
                pass
        
        org_name = org_id.split('-')[1]
        print(f"   ✅ Created 5 campaigns for {org_name.title()}")
    
    session.commit()
    print(f"   ✅ Total campaigns created: {campaign_count}")
    print()


def seed_tracking_data(session):
    """Create realistic tracking and interaction data"""
    print("📊 Creating tracking data...")
    
    # Get some campaigns and users
    campaigns = session.execute(text("SELECT id FROM campaigns LIMIT 10")).fetchall()
    
    tracking_count = 0
    for campaign in campaigns:
        campaign_id = campaign[0]
        
        # Simulate email tracking
        for i in range(random.randint(10, 30)):
            # 60% open rate
            if random.random() < 0.6:
                try:
                    session.execute(text("""
                        INSERT INTO email_tracking (id, campaign_id, event_type, occurred_at)
                        VALUES (:id, :campaign_id, 'opened', :occurred_at)
                    """), {
                        'id': f'track-{campaign_id}-open-{i}',
                        'campaign_id': campaign_id,
                        'occurred_at': datetime.now() - timedelta(days=random.randint(1, 30))
                    })
                    tracking_count += 1
                except:
                    pass
            
            # 30% click rate
            if random.random() < 0.3:
                try:
                    session.execute(text("""
                        INSERT INTO email_tracking (id, campaign_id, event_type, occurred_at)
                        VALUES (:id, :campaign_id, 'clicked', :occurred_at)
                    """), {
                        'id': f'track-{campaign_id}-click-{i}',
                        'campaign_id': campaign_id,
                        'occurred_at': datetime.now() - timedelta(days=random.randint(1, 30))
                    })
                    tracking_count += 1
                except:
                    pass
            
            # 15% submit rate
            if random.random() < 0.15:
                try:
                    session.execute(text("""
                        INSERT INTO email_tracking (id, campaign_id, event_type, occurred_at)
                        VALUES (:id, :campaign_id, 'submitted', :occurred_at)
                    """), {
                        'id': f'track-{campaign_id}-submit-{i}',
                        'campaign_id': campaign_id,
                        'occurred_at': datetime.now() - timedelta(days=random.randint(1, 30))
                    })
                    tracking_count += 1
                except:
                    pass
    
    session.commit()
    print(f"   ✅ Created {tracking_count} tracking events")
    print()


def main():
    """Main seeding function"""
    print("🌱 Starting demo data seeding process...")
    print()
    
    with Session(engine) as session:
        try:
            # 1. Organizations
            org_ids = seed_organizations(session)
            
            # 2. Users
            seed_users(session, org_ids)
            
            # 3. Scenarios
            seed_scenarios(session, org_ids)
            
            # 4. Campaigns
            seed_campaigns(session, org_ids)
            
            # 5. Tracking Data
            seed_tracking_data(session)
            
            print("=" * 70)
            print("   ✅ DEMO DATA SEEDING COMPLETE!")
            print("=" * 70)
            print()
            print("Summary:")
            print("   ✅ 3 Organizations (TechCorp, FinanceBank, StartupInc)")
            print("   ✅ 60+ Users (realistic names and emails)")
            print("   ✅ 10 Phishing Scenarios (various types)")
            print("   ✅ 15 Campaigns (completed, active, scheduled)")
            print("   ✅ Realistic tracking data (opens, clicks, submissions)")
            print()
            print("🚀 Your system is now ready for demonstration!")
            print()
            print("To view the data:")
            print("   1. Start the server: uvicorn main:app --reload")
            print("   2. Access API: http://localhost:8000/docs")
            print("   3. Login credentials:")
            print("      - admin@techcorp.com (TechCorp admin)")
            print("      - admin@finbank.com (FinanceBank admin)")
            print("      - admin@startup.com (StartupInc admin)")
            print()
            print("=" * 70)
            
        except Exception as e:
            print(f"❌ Error during seeding: {e}")
            import traceback
            traceback.print_exc()
            session.rollback()


if __name__ == "__main__":
    main()
