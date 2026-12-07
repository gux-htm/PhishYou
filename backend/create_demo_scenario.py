"""Create a demo scenario with all required fields."""
from pathlib import Path
import sys

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from core.database import SessionLocal, engine
from core.security import get_password_hash
from models import Organization, User, Policy, Scenario
from sqlalchemy import text

def create_demo_scenario(org_name="demo-org"):
    """Create a demo scenario with English and Urdu variants."""
    
    # Create organization
    with SessionLocal() as db:
        # Check if organization exists
        org = db.execute(
            text("SELECT id FROM organizations_v2 WHERE name = :name"),
            {"name": org_name}
        ).fetchone()
        
        if not org:
            print(f"Creating organization: {org_name}")
            org_result = db.execute(
                text("""
                    INSERT INTO organizations_v2 (name, display_name, created_by)
                    VALUES (:name, :display_name, :admin_email)
                    RETURNING id
                """),
                {
                    "name": org_name,
                    "display_name": f"{org_name} Organization",
                    "admin_email": "admin@example.invalid"
                }
            )
            org_id = org_result.fetchone()[0]
        else:
            org_id = org[0]
            print(f"Organization already exists: {org_id}")
        
        # Get admin user
        admin = db.execute(
            text("""
                SELECT id, email FROM users_v2 
                WHERE organization_id = :org_id AND role = 'administrator'
                LIMIT 1
            """),
            {"org_id": org_id}
        ).fetchone()
        
        if not admin:
            print(f"Creating admin user for {org_name}")
            # Create admin user
            admin_result = db.execute(
                text("""
                    INSERT INTO users_v2 (organization_id, email, name, role, is_active, password_hash)
                    VALUES (:org_id, :email, :name, :role, true, :password_hash)
                    RETURNING id
                """),
                {
                    "org_id": org_id,
                    "email": "admin@example.invalid",
                    "name": "Admin User",
                    "role": "administrator",
                    "password_hash": get_password_hash("DemoPassword123!")
                }
            )
            admin_id = admin_result.fetchone()[0]
        else:
            admin_id = admin[0]
            print(f"Admin user exists: {admin_id}")
        
        # Create policy
        policy_result = db.execute(
            text("""
                INSERT INTO policies_v2 (organization_id, created_by, title, content, status)
                VALUES (:org_id, :admin_id, :title, :content, 'draft')
                RETURNING id
            """),
            {
                "org_id": org_id,
                "admin_id": admin_id,
                "title": "Email Security Policy",
                "content": "Always verify email senders and don't click on suspicious links."
            }
        )
        policy_id = policy_result.fetchone()[0]
        print(f"Policy created: {policy_id}")
        
        # Create scenario with all required fields
        # English variant
        en_subject = "Urgent: Account Verification Required"
        en_body = """Dear Employee,

Your account requires immediate verification due to unusual activity.

Please verify your account within 24 hours to avoid suspension.

Best regards,
IT Security Team"""
        en_verification = "Contact IT Security at it-security@company.com"
        en_debrief = """This email is a phishing simulation designed to test your ability to recognize suspicious messages.

Red flags:
- Urgent language
- Generic greeting
- Request for account verification
- No specific details about the issue"""
        en_lesson = """Always verify unexpected requests by contacting the sender through a known trusted method.

Don't click on links in suspicious emails. Instead, visit the official website directly."""
        
        # Urdu variant
        ur_subject = "فوری: اکاؤنٹ کی تصدیق درکار ہے"
        ur_body = """محترم ملازم،

آپ کے اکاؤنٹ میں غیر معمولی سرگرمی کی وجہ سے اس کی فوری تصدیق درکار ہے۔

آپ کے اکاؤنٹ کی تعلیمات کی تصدیق کریں تاکہ اسے معطلی سے بچایا جا سکے۔

بہترین regards،
آئی ٹی سیکیورٹی ٹیم"""
        ur_verification = "آئی ٹی سیکیورٹی سے رابطہ کریں: it-security@company.com"
        ur_debrief = """یہ ای میل ایک فشنگ سیمولیشن ہے جو آپ کی عرصہ دراز سے بچنے کی صلاحیت کو جانچنے کے لیے ہے۔

سرخ جھنڈے:
- فوری زبان
- جنرک سلام
- اکاؤنٹ تصدیق کی درخواست"""
        ur_lesson = """ہمیشہ ایک جانے والے قابلِ اعتماد طریقے سے بروازے کی تصدیق کریں۔

مشکوک ای میل میں لنک پر کلک نہ کریں۔ باإصداقت کی ویب سائٹ پر براہِ راست جائیں۔"""
        
        scenario_result = db.execute(
            text("""
                INSERT INTO scenarios_v2 (
                    organization_id, created_by, title, status,
                    suspicious, objective, difficulty,
                    variants
                )
                VALUES (
                    :org_id, :admin_id, :title, 'approved',
                    true, :objective, 'medium',
                    :variants
                )
                RETURNING id
            """),
            {
                "org_id": org_id,
                "admin_id": admin_id,
                "title": "Urgent Account Verification",
                "objective": "Independent verification",
                "variants": {
                    "en": {
                        "baseline": {
                            "subject": en_subject,
                            "body": en_body,
                            "verification": en_verification,
                            "debrief": en_debrief,
                            "lesson": en_lesson
                        },
                        "followup": {
                            "subject": en_subject + " - Follow Up",
                            "body": en_body + "\n\nThis is a follow-up message.",
                            "verification": en_verification,
                            "debrief": en_debrief + "\n\nFollow up debrief.",
                            "lesson": en_lesson + "\n\nFollow up lesson."
                        }
                    },
                    "ur": {
                        "baseline": {
                            "subject": ur_subject,
                            "body": ur_body,
                            "verification": ur_verification,
                            "debrief": ur_debrief,
                            "lesson": ur_lesson
                        },
                        "followup": {
                            "subject": ur_subject + " - Follow Up",
                            "body": ur_body + "\n\nیہ فول اپ پیغام ہے۔",
                            "verification": ur_verification,
                            "debrief": ur_debrief + "\n\nفول اپ ڈیبریف۔",
                            "lesson": ur_lesson + "\n\nفول اپ لیسن۔"
                        }
                    }
                }
            }
        )
        scenario_id = scenario_result.fetchone()[0]
        
        # Link scenario to policy
        db.execute(
            text("""
                INSERT INTO policy_scenarios (policy_id, scenario_id)
                VALUES (:policy_id, :scenario_id)
            """),
            {"policy_id": policy_id, "scenario_id": scenario_id}
        )
        
        db.commit()
        
        print(f"\n✅ Scenario created successfully!")
        print(f"Scenario ID: {scenario_id}")
        print(f"\nThe scenario includes:")
        print(f"- English baseline and followup")
        print(f"- Urdu baseline and followup")
        print(f"- All required fields (subject, body, verification, debrief, lesson)")
        print(f"\nYou can now use this scenario in campaigns!")

if __name__ == "__main__":
    create_demo_scenario()
