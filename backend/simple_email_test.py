import sys
sys.path.insert(0, '.')

print("Testing email service...")
from services.email_service import EmailService

service = EmailService()
print(f"Provider: {service.provider}")
print(f"Demo Mode: {service.demo_mode}")
print(f"Email Enabled: {service.email_enabled}")
print(f"SMTP Configured: {bool(service.smtp_user and service.smtp_pass)}")
print("✅ Email service initialized successfully!")
