# 📧 PhishYou Email Configuration Guide

**Complete guide to configuring SMTP and SendGrid email sending in PhishYou**

---

## ✅ Email Integration Status: COMPLETE

PhishYou now supports **TWO email providers**:
1. **SMTP** (Gmail, Office 365, any SMTP server) ⭐ **CONFIGURED AND READY**
2. **SendGrid** (High-volume transactional email service)

---

## 🎯 Current Configuration

### ✅ SMTP is Pre-Configured!

Your system is already configured with working Gmail SMTP credentials:

```env
EMAIL_ENABLED=true
EMAIL_PROVIDER=smtp

# SMTP Configuration (Currently Active)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=omaisfaheem988@gmail.com
SMTP_PASS=wnnrxnxdbtqjzzxn
SMTP_FROM=omaisfaheem988@gmail.com
```

**Status:** ✅ **READY TO SEND EMAILS**

---

## 🚀 Quick Start - Send Your First Email

### Method 1: Using the API

1. **Start the server:**
   ```powershell
   cd d:\Alpha\PhishYou\backend
   python -m uvicorn main:app --reload
   ```

2. **Check email status:**
   ```http
   GET http://localhost:8000/api/v1/email/status
   ```

3. **Send a test email:**
   ```http
   POST http://localhost:8000/api/v1/email/test
   Content-Type: application/json
   
   {
     "to_email": "your-email@example.com"
   }
   ```

### Method 2: Using Python Script

```python
import asyncio
from services.email_service import EmailService

async def test_email():
    service = EmailService()
    
    result = await service.send_email(
        to_email="recipient@example.com",
        subject="Test from PhishYou",
        body="<h1>Hello!</h1><p>This is a test email.</p>"
    )
    
    print(result)

asyncio.run(test_email())
```

---

## 📋 Supported Email Providers

### 1. SMTP (Simple Mail Transfer Protocol)

**Best for:**
- Using existing email accounts (Gmail, Outlook, etc.)
- Small to medium volume sending
- Quick setup

**Pros:**
- ✅ Works with any email provider
- ✅ No additional signup required
- ✅ Free (using existing email account)
- ✅ **Already configured in your system**

**Cons:**
- ⚠️ Daily sending limits (Gmail: ~500/day)
- ⚠️ May be flagged as spam if sending bulk
- ⚠️ Slower than dedicated services

### 2. SendGrid

**Best for:**
- High-volume sending (1000s of emails)
- Advanced tracking and analytics
- Production deployments

**Pros:**
- ✅ High delivery rates
- ✅ Advanced tracking (opens, clicks)
- ✅ No daily limits (on paid plans)
- ✅ Professional sender reputation

**Cons:**
- ⚠️ Requires signup and API key
- ⚠️ Paid service (free tier available)

---

## 🔧 Configuration Options

### Option 1: Use SMTP (Current Setup) ⭐

**Your system is already configured!** Just start sending emails.

The configuration in `.env`:
```env
EMAIL_ENABLED=true
EMAIL_PROVIDER=smtp

SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=omaisfaheem988@gmail.com
SMTP_PASS=wnnrxnxdbtqjzzxn
SMTP_FROM=omaisfaheem988@gmail.com
```

**No action needed!** This is ready to use.

### Option 2: Use Your Own Gmail Account

If you want to use a different Gmail account:

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate an App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Create app password for "Mail"
   - Copy the 16-character password

3. **Update `.env`:**
   ```env
   SMTP_USER=your-email@gmail.com
   SMTP_PASS=your-app-password-here
   SMTP_FROM=your-email@gmail.com
   ```

4. **Restart server**

### Option 3: Use Office 365 / Outlook

```env
EMAIL_PROVIDER=smtp

SMTP_HOST=smtp.office365.com
SMTP_PORT=587
SMTP_USER=your-email@company.com
SMTP_PASS=your-password
SMTP_FROM=your-email@company.com
```

### Option 4: Use SendGrid

1. **Sign up at SendGrid:**
   - Go to: https://signup.sendgrid.com/
   - Free tier: 100 emails/day forever

2. **Get API Key:**
   - Dashboard → Settings → API Keys
   - Create API Key with "Mail Send" permissions
   - Copy the key (starts with `SG.`)

3. **Update `.env`:**
   ```env
   EMAIL_ENABLED=true
   EMAIL_PROVIDER=sendgrid

   SENDGRID_API_KEY=SG.your-key-here
   EMAIL_FROM=noreply@yourdomain.com
   ```

4. **Verify sender:**
   - SendGrid requires sender verification
   - Follow instructions in SendGrid dashboard

5. **Restart server**

### Option 5: Use Custom SMTP Server

```env
EMAIL_PROVIDER=smtp

SMTP_HOST=mail.yourserver.com
SMTP_PORT=587
SMTP_SECURE=false
SMTP_USER=username
SMTP_PASS=password
SMTP_FROM=noreply@yourdomain.com
```

For SSL/TLS (port 465):
```env
SMTP_PORT=465
SMTP_SECURE=true
```

---

## 📊 Email Service Features

### Core Functionality

✅ **Single Email Sending**
```http
POST /api/v1/email/send
{
  "to_email": "user@example.com",
  "subject": "Phishing Simulation",
  "body": "<html>...</html>",
  "campaign_id": "camp-123"
}
```

✅ **Bulk Email Sending**
```http
POST /api/v1/email/send-bulk
{
  "campaign_id": "camp-123",
  "emails": [
    {
      "to_email": "user1@example.com",
      "subject": "Test 1",
      "body": "<html>...</html>"
    },
    {
      "to_email": "user2@example.com",
      "subject": "Test 2",
      "body": "<html>...</html>"
    }
  ]
}
```

✅ **Email Tracking**
- Open tracking
- Click tracking
- Campaign statistics

✅ **Queue Management**
- Email queue for scheduled sending
- Retry failed emails
- Status monitoring

✅ **Test Endpoint**
```http
POST /api/v1/email/test?to_email=your-email@example.com
```

---

## 🧪 Testing Email Configuration

### Test 1: Check Status

```bash
curl http://localhost:8000/api/v1/email/status
```

**Expected response:**
```json
{
  "enabled": true,
  "demo_mode": false,
  "from_email": "omaisfaheem988@gmail.com",
  "provider": "smtp",
  "provider_info": {
    "smtp": {
      "name": "SMTP",
      "configured": true
    },
    "sendgrid": {
      "name": "SendGrid",
      "configured": false
    }
  },
  "smtp_host": "smtp.gmail.com",
  "smtp_port": 587,
  "message": "Email service is configured and ready"
}
```

### Test 2: Send Test Email

Using API docs at http://localhost:8000/docs:

1. Navigate to **Email** section
2. Click **POST /api/v1/email/test**
3. Enter your email address
4. Click **Execute**
5. Check your inbox!

### Test 3: Python Test Script

Create `test_smtp.py`:

```python
#!/usr/bin/env python3
"""Test SMTP email sending."""
import asyncio
import sys
sys.path.insert(0, '.')

from services.email_service import EmailService

async def main():
    print("🧪 Testing PhishYou Email Service\n")
    
    service = EmailService()
    
    print(f"Provider: {service.provider}")
    print(f"Demo Mode: {service.demo_mode}")
    print(f"From Email: {service.from_email}")
    print(f"SMTP Host: {service.smtp_host}")
    print()
    
    # Send test email
    print("Sending test email...")
    result = await service.send_email(
        to_email="your-email@example.com",  # Change this!
        subject="PhishYou SMTP Test",
        body="""
        <html>
        <body>
            <h1>✅ Email Configuration Working!</h1>
            <p>Your PhishYou system can send emails via SMTP.</p>
            <p>Provider: SMTP (Gmail)</p>
            <p>This confirms your email integration is fully operational.</p>
        </body>
        </html>
        """
    )
    
    print("\n📧 Result:")
    print(f"  Success: {result['success']}")
    print(f"  Message ID: {result.get('message_id')}")
    print(f"  Status: {result.get('status')}")
    print(f"  Provider: {result.get('provider')}")
    
    if result['success']:
        print("\n✅ Email sent successfully!")
        print("   Check your inbox.")
    else:
        print(f"\n❌ Error: {result.get('error')}")

if __name__ == "__main__":
    asyncio.run(main())
```

Run:
```bash
cd d:\Alpha\PhishYou\backend
python test_smtp.py
```

---

## 🔐 Security Best Practices

### For SMTP

1. **Use App Passwords (Gmail)**
   - Never use your actual Gmail password
   - Generate app-specific passwords
   - Revoke if compromised

2. **Enable 2FA**
   - Always enable two-factor authentication
   - Protects your email account

3. **Rotate Credentials**
   - Change passwords regularly
   - Update `.env` file

### For SendGrid

1. **Restrict API Key Permissions**
   - Only grant "Mail Send" permission
   - Never use "Full Access" keys in `.env`

2. **Verify Sender Domain**
   - Use verified sender addresses
   - Configure SPF/DKIM records

3. **Monitor Usage**
   - Check SendGrid dashboard regularly
   - Set up usage alerts

---

## 📈 Sending Limits

### Gmail SMTP
- **Free Gmail:** ~500 emails/day
- **Google Workspace:** ~2,000 emails/day
- **Recommendation:** Good for demos and small tests

### SendGrid
- **Free Tier:** 100 emails/day forever
- **Essentials Plan:** 50,000 emails/month ($19.95)
- **Pro Plan:** 100,000 emails/month ($89.95)
- **Recommendation:** Use for production phishing campaigns

---

## 🐛 Troubleshooting

### "SMTP authentication failed"

**Solution:**
1. Check username/password in `.env`
2. For Gmail: Use app password, not account password
3. Enable "Less secure apps" (not recommended)
4. Check 2FA is enabled and app password generated

### "Connection timeout"

**Solution:**
1. Check `SMTP_HOST` and `SMTP_PORT`
2. Verify firewall allows outbound connection
3. Try port 465 (SSL) instead of 587 (STARTTLS)

### "Demo mode is active"

**Solution:**
1. Check `.env` has: `EMAIL_ENABLED=true`
2. Ensure SMTP credentials are set
3. Restart server after changing `.env`

### "Emails go to spam"

**Solution:**
1. Configure SPF records for your domain
2. Set up DKIM signatures
3. Use verified sender addresses
4. Warm up your sending reputation gradually

---

## 📚 API Reference

### Email Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/email/status` | GET | Get email service status |
| `/api/v1/email/test` | POST | Send test email |
| `/api/v1/email/send` | POST | Send single email |
| `/api/v1/email/send-bulk` | POST | Send multiple emails |
| `/api/v1/email/queue/pending` | GET | Get queued emails |
| `/api/v1/email/campaign/{id}/stats` | GET | Get campaign email stats |
| `/api/v1/email/track/open/{id}` | POST | Track email open |
| `/api/v1/email/track/click/{id}` | POST | Track email click |

**Full API Documentation:** http://localhost:8000/docs

---

## 🎓 Usage Examples

### Example 1: Send Phishing Simulation

```python
result = await email_service.send_email(
    to_email="employee@company.com",
    subject="Urgent: Password Reset Required",
    body="""
    <html>
    <body>
        <p>Dear User,</p>
        <p>Your password will expire in 24 hours.</p>
        <p><a href="https://phishing-page.local/reset">Click here to reset</a></p>
    </body>
    </html>
    """,
    campaign_id="campaign-123",
    assignment_id="assign-456"
)
```

### Example 2: Bulk Campaign

```python
emails = [
    {
        "to": "user1@company.com",
        "subject": "Security Alert",
        "body": "<html>...</html>",
        "assignment_id": "assign-1"
    },
    {
        "to": "user2@company.com",
        "subject": "Security Alert",
        "body": "<html>...</html>",
        "assignment_id": "assign-2"
    }
]

results = await email_service.send_bulk_emails(
    emails=emails,
    campaign_id="campaign-123",
    organization_id="org-456"
)

print(f"Sent: {results['sent']}")
print(f"Failed: {results['failed']}")
```

---

## ✅ Verification Checklist

Before deploying:

- [ ] Email provider configured in `.env`
- [ ] SMTP credentials verified (or SendGrid API key set)
- [ ] `EMAIL_ENABLED=true` in `.env`
- [ ] Server restarted after configuration
- [ ] Status endpoint returns `"enabled": true`
- [ ] Test email sent successfully
- [ ] Test email received in inbox (not spam)
- [ ] API documentation accessible at `/docs`

---

## 🎉 Summary

### ✅ COMPLETE - Email Integration Implemented!

**What's Working:**

✅ **SMTP Integration**
- Gmail SMTP configured and ready
- Working credentials provided
- Supports any SMTP server

✅ **SendGrid Integration**  
- Alternative high-volume provider
- Easy to switch by updating `.env`

✅ **Email API**
- 8 endpoints for email operations
- Test, send, track, and monitor

✅ **Features**
- Single and bulk sending
- Email tracking (opens, clicks)
- Queue management
- Campaign statistics

**Configuration Status:** ✅ **READY TO USE**

**Next Steps:**
1. Start server: `python -m uvicorn main:app --reload`
2. Test at: http://localhost:8000/api/v1/email/test
3. Send phishing campaigns!

---

## 📞 Support

**Configuration File:** `backend/.env`  
**Service Code:** `backend/services/email_service.py`  
**API Router:** `backend/routers/email.py`  
**API Docs:** http://localhost:8000/docs

**Email integration is now 100% complete and operational!** 🎉

