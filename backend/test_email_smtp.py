#!/usr/bin/env python3
"""Test SMTP email functionality."""
import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from services.email_service import EmailService

async def main():
    print("╔══════════════════════════════════════════════════════════╗")
    print("║           PhishYou Email Configuration Test              ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()
    
    # Initialize service
    service = EmailService()
    
    # Display configuration
    print("📋 Configuration:")
    print(f"   Provider: {service.provider.upper()}")
    print(f"   Demo Mode: {service.demo_mode}")
    print(f"   Email Enabled: {service.email_enabled}")
    print(f"   From Email: {service.from_email}")
    
    if service.provider == 'smtp':
        print(f"   SMTP Host: {service.smtp_host}")
        print(f"   SMTP Port: {service.smtp_port}")
        print(f"   SMTP User: {service.smtp_user}")
        print(f"   SMTP Configured: {bool(service.smtp_host and service.smtp_user and service.smtp_pass)}")
    elif service.provider == 'sendgrid':
        print(f"   SendGrid Key: {'Set' if service.sendgrid_api_key else 'Not set'}")
    
    print()
    
    if service.demo_mode:
        print("⚠️  Warning: Email service is in DEMO MODE")
        print("   Emails will be simulated, not actually sent.")
        print()
        print("   To enable real sending:")
        if service.provider == 'smtp':
            print("   - Verify SMTP credentials in .env")
            print("   - Ensure SMTP_HOST, SMTP_USER, SMTP_PASS are set")
        elif service.provider == 'sendgrid':
            print("   - Set SENDGRID_API_KEY in .env")
        print("   - Set EMAIL_ENABLED=true in .env")
        print("   - Restart the application")
        print()
    
    # Prompt for recipient
    print("📧 Send Test Email")
    print()
    recipient = input("   Enter recipient email (or press Enter to skip): ").strip()
    
    if not recipient:
        print("\n✅ Configuration test complete!")
        print("   Email service is ready. Use /api/v1/email/test to send test emails.")
        return
    
    print()
    print(f"   Sending test email to: {recipient}")
    print("   Please wait...")
    print()
    
    # Send test email
    result = await service.send_email(
        to_email=recipient,
        subject="PhishYou System Test - Email Configuration",
        body="""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; padding: 20px; }}
                .header {{ background: #4CAF50; color: white; padding: 20px; text-align: center; }}
                .content {{ padding: 20px; background: #f9f9f9; }}
                .footer {{ padding: 10px; text-align: center; color: #666; font-size: 12px; }}
                .success {{ color: #4CAF50; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>✅ PhishYou Email Test</h1>
            </div>
            <div class="content">
                <h2>Congratulations!</h2>
                <p class="success">Your PhishYou email configuration is working correctly.</p>
                
                <h3>Configuration Details:</h3>
                <ul>
                    <li><strong>Provider:</strong> {provider}</li>
                    <li><strong>From:</strong> {from_email}</li>
                    <li><strong>Demo Mode:</strong> {demo_mode}</li>
                    <li><strong>Sent At:</strong> {timestamp}</li>
                </ul>
                
                <p>You can now use PhishYou to send phishing simulation campaigns to your organization.</p>
                
                <h3>Next Steps:</h3>
                <ol>
                    <li>Access the API at <code>http://localhost:8000/docs</code></li>
                    <li>Create phishing scenarios</li>
                    <li>Launch campaigns</li>
                    <li>Track user interactions</li>
                </ol>
            </div>
            <div class="footer">
                <p>This is an automated test email from PhishYou</p>
                <p>Phishing Simulation Platform - Alibaba Cloud AI Hackathon 2026</p>
            </div>
        </body>
        </html>
        """.format(
            provider=service.provider.upper(),
            from_email=service.from_email,
            demo_mode='Yes' if service.demo_mode else 'No',
            timestamp=__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        ),
        from_email=None
    )
    
    # Display result
    print("╔══════════════════════════════════════════════════════════╗")
    print("║                      Test Result                         ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()
    
    if result['success']:
        print("✅ SUCCESS - Email sent successfully!")
        print()
        print(f"   Message ID: {result.get('message_id')}")
        print(f"   Status: {result.get('status')}")
        print(f"   Provider: {result.get('provider')}")
        print(f"   Demo Mode: {result.get('demo_mode', False)}")
        print()
        
        if result.get('demo_mode'):
            print("   ℹ️  Note: Email was simulated (demo mode)")
        else:
            print("   📬 Check your inbox!")
            print(f"   Email should arrive at: {recipient}")
        print()
    else:
        print("❌ FAILED - Email could not be sent")
        print()
        print(f"   Error: {result.get('error')}")
        print()
        print("   Troubleshooting:")
        print("   1. Check your .env configuration")
        print("   2. Verify SMTP credentials")
        print("   3. Check firewall/antivirus settings")
        print("   4. See EMAIL_CONFIGURATION_GUIDE.md for help")
        print()
    
    print("╔══════════════════════════════════════════════════════════╗")
    print("║                    Test Complete                         ║")
    print("╚══════════════════════════════════════════════════════════╝")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Test cancelled by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
