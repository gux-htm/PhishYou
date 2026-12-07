import sys
sys.path.insert(0, '.')

from dotenv import load_dotenv
load_dotenv()

from services.email_service import EmailService

service = EmailService()

print("=" * 60)
print("EMAIL SYSTEM STATUS")
print("=" * 60)
print(f"Provider:        {service.provider}")
print(f"Demo Mode:       {service.demo_mode}")
print(f"Email Enabled:   {service.email_enabled}")
print(f"SMTP Host:       {service.smtp_host}")
print(f"SMTP Port:       {service.smtp_port}")
print(f"SMTP User:       {service.smtp_user}")
print(f"SMTP Configured: {bool(service.smtp_host and service.smtp_user and service.smtp_pass)}")
print(f"From Email:      {service.from_email}")
print("=" * 60)

if service.demo_mode:
    print("STATUS: Demo Mode (credentials not fully loaded)")
else:
    print("STATUS: READY TO SEND EMAILS ✅")

print("=" * 60)
