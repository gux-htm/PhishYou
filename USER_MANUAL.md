# PhishYou - User Manual
## Comprehensive Guide to Phishing Simulation Platform

**Version:** 1.0.0  
**Date:** January 2026  
**Project:** Final Year Project (FYP) - BiSecT  
**Institution:** Emerson University  
**Author:** Kamil Omais  

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [System Requirements](#2-system-requirements)
3. [Installation Guide](#3-installation-guide)
4. [Configuration](#4-configuration)
5. [Getting Started](#5-getting-started)
6. [User Roles and Permissions](#6-user-roles-and-permissions)
7. [Creating Phishing Campaigns](#7-creating-phishing-campaigns)
8. [Landing Page Management](#8-landing-page-management)
9. [Email Configuration](#9-email-configuration)
10. [Analytics and Reporting](#10-analytics-and-reporting)
11. [Advanced Features](#11-advanced-features)
12. [Troubleshooting](#12-troubleshooting)
13. [API Documentation](#13-api-documentation)
14. [Security Best Practices](#14-security-best-practices)
15. [FAQ](#15-faq)

---

## 1. Introduction

### 1.1 What is PhishYou?

PhishYou is a comprehensive phishing simulation and security awareness training platform designed to help organizations identify and mitigate phishing vulnerabilities. The platform enables security teams to:

- Create realistic phishing campaigns
- Track user behavior and interactions
- Analyze susceptibility patterns using AI
- Generate detailed security reports
- Train employees on phishing awareness

### 1.2 Key Features

**Campaign Management**
- Multi-scenario phishing campaigns
- Scheduled and immediate deployment
- Template-based email creation
- Custom landing pages

**Behavioral Analytics**
- Real-time interaction tracking
- Timing analysis (Hesitation, Reading, Decision patterns)
- Resistance detection (Email Client, Tab Switching, URL hover behavior)
- Risk scoring and classification

**AI-Powered Insights**
- Alibaba Cloud Qwen AI integration
- Predictive susceptibility analysis
- Personalized training recommendations
- Automated reporting

**Multi-tenancy**
- Organization isolation
- Role-based access control (RBAC)
- Department/team grouping
- Custom branding per organization

### 1.3 Target Audience

- **Security Administrators:** Manage campaigns and monitor organization security
- **Security Analysts:** Analyze phishing simulation results
- **IT Managers:** Oversee security training programs
- **Compliance Officers:** Generate security compliance reports

---

## 2. System Requirements

### 2.1 Server Requirements

**Minimum Requirements:**
- **CPU:** 2 cores (2.0 GHz)
- **RAM:** 4 GB
- **Storage:** 20 GB SSD
- **OS:** Windows 10/11, Ubuntu 20.04+, macOS 11+

**Recommended for Production:**
- **CPU:** 4+ cores (3.0 GHz)
- **RAM:** 8 GB+
- **Storage:** 50 GB SSD
- **OS:** Ubuntu 22.04 LTS or Windows Server 2019+

### 2.2 Software Dependencies

**Backend:**
- Python 3.9+
- FastAPI 0.104+
- SQLAlchemy 2.0+
- PostgreSQL 13+ or SQLite 3.35+
- Redis 6.0+ (optional, for caching)

**Frontend:**
- Node.js 16+
- React 18+
- npm or yarn

**Email Services:**
- SMTP server (Gmail, Outlook, Custom)
- SendGrid API (optional alternative)

### 2.3 Network Requirements

- **Port 8000:** Backend API server
- **Port 3000:** Frontend development server
- **Port 587:** SMTP (TLS)
- **Port 465:** SMTP (SSL)
- **Outbound HTTPS:** For email sending and AI API calls

---

## 3. Installation Guide

### 3.1 Quick Installation (Development)

**Step 1: Clone Repository**
```bash
git clone https://github.com/yourusername/PhishYou.git
cd PhishYou
```

**Step 2: Backend Setup**
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

**Step 3: Database Initialization**
```bash
# Create .env file
cp .env.example .env

# Edit .env with your settings
# Then initialize database
alembic upgrade head

# Seed demo data
python seed_demo_data.py
```

**Step 4: Start Backend**
```bash
uvicorn main:app --reload
```

**Step 5: Frontend Setup** (in new terminal)
```bash
cd frontend
npm install
npm start
```

**Step 6: Access Application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### 3.2 Production Installation

**Step 1: Environment Setup**
```bash
# Create production user
sudo useradd -m -s /bin/bash phishyou
sudo su - phishyou

# Clone repository
git clone https://github.com/yourusername/PhishYou.git
cd PhishYou
```

**Step 2: Backend Production Setup**
```bash
cd backend
python3.9 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Production environment
cp .env.example .env.production
nano .env.production
# Set DATABASE_URL to PostgreSQL
# Set EMAIL_PROVIDER and credentials
# Set SECRET_KEY to secure random string
# Set ENVIRONMENT=production
```

**Step 3: Database Setup (PostgreSQL)**
```bash
# Install PostgreSQL
sudo apt update
sudo apt install postgresql postgresql-contrib

# Create database and user
sudo -u postgres psql
CREATE DATABASE phishyou_production;
CREATE USER phishyou_user WITH PASSWORD 'secure_password_here';
GRANT ALL PRIVILEGES ON DATABASE phishyou_production TO phishyou_user;
\q

# Update .env.production
DATABASE_URL=postgresql://phishyou_user:secure_password_here@localhost/phishyou_production

# Run migrations
alembic upgrade head
```

**Step 4: Configure Systemd Service**
```bash
sudo nano /etc/systemd/system/phishyou.service
```

Add:
```ini
[Unit]
Description=PhishYou Backend API
After=network.target postgresql.service

[Service]
Type=simple
User=phishyou
WorkingDirectory=/home/phishyou/PhishYou/backend
Environment="PATH=/home/phishyou/PhishYou/backend/venv/bin"
ExecStart=/home/phishyou/PhishYou/backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

**Step 5: Setup Nginx Reverse Proxy**
```bash
sudo apt install nginx

sudo nano /etc/nginx/sites-available/phishyou
```

Add:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

**Step 6: Enable and Start Services**
```bash
# Enable Nginx site
sudo ln -s /etc/nginx/sites-available/phishyou /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Start PhishYou service
sudo systemctl enable phishyou
sudo systemctl start phishyou
sudo systemctl status phishyou
```

**Step 7: SSL Setup (Let's Encrypt)**
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

---

## 4. Configuration

### 4.1 Environment Variables (.env)

Create a `.env` file in the `backend/` directory with the following:

```env
# Application
ENVIRONMENT=development
SECRET_KEY=your-secret-key-here-use-openssl-rand-hex-32
DEBUG=true

# Database
DATABASE_URL=sqlite:///./phishyou.db
# Production: postgresql://user:password@localhost/phishyou_production

# Email Configuration
EMAIL_ENABLED=true
EMAIL_PROVIDER=smtp
# Options: smtp, sendgrid

# SMTP Configuration (if EMAIL_PROVIDER=smtp)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-app-password
SMTP_FROM=your-email@gmail.com

# SendGrid Configuration (if EMAIL_PROVIDER=sendgrid)
SENDGRID_API_KEY=SG.your-sendgrid-api-key
SENDGRID_FROM_EMAIL=noreply@yourdomain.com
SENDGRID_FROM_NAME=PhishYou Platform

# Alibaba Cloud AI
ALIBABA_CLOUD_API_KEY=your-qwen-api-key
AI_ENABLED=true

# Security
JWT_EXPIRY_HOURS=24
BCRYPT_ROUNDS=12

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/phishyou.log

# Frontend URL (for CORS)
FRONTEND_URL=http://localhost:3000
```

### 4.2 Email Provider Setup

#### Option 1: Gmail SMTP

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate App Password:**
   - Go to Google Account → Security
   - Select "2-Step Verification"
   - Scroll to "App passwords"
   - Generate password for "Mail" and "Other device"
3. **Update .env:**
   ```env
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USER=youremail@gmail.com
   SMTP_PASS=your-16-char-app-password
   ```

#### Option 2: SendGrid

1. **Create SendGrid Account** at sendgrid.com
2. **Generate API Key:**
   - Settings → API Keys → Create API Key
   - Choose "Full Access" or "Mail Send"
3. **Update .env:**
   ```env
   EMAIL_PROVIDER=sendgrid
   SENDGRID_API_KEY=SG.xxxxxxxxxxxxxxxxxxxxxxx
   SENDGRID_FROM_EMAIL=noreply@yourdomain.com
   ```

### 4.3 Database Configuration

#### SQLite (Development)
```env
DATABASE_URL=sqlite:///./phishyou.db
```

#### PostgreSQL (Production)
```env
DATABASE_URL=postgresql://username:password@localhost:5432/phishyou_db
```

#### MySQL (Alternative)
```env
DATABASE_URL=mysql+pymysql://username:password@localhost:3306/phishyou_db
```

### 4.4 Alibaba Cloud AI Setup

1. **Create Alibaba Cloud Account**
2. **Enable Qwen AI Service**
3. **Generate API Key**
4. **Update .env:**
   ```env
   ALIBABA_CLOUD_API_KEY=your-api-key
   AI_ENABLED=true
   ```

---

## 5. Getting Started

### 5.1 First Login

After installation, access the application at http://localhost:3000

**Default Admin Credentials:**
- **Email:** admin@techcorp.com
- **Password:** Admin123!

**Demo Organization Accounts:**
- TechCorp: admin@techcorp.com / Admin123!
- FinanceBank: admin@finbank.com / Admin123!
- StartupInc: admin@startup.com / Admin123!

### 5.2 Dashboard Overview

The dashboard displays:

**Top Metrics:**
- Active Campaigns
- Total Users Targeted
- Overall Click Rate
- Submission Rate

**Recent Activity:**
- Latest phishing interactions
- Recent campaign launches
- User susceptibility alerts

**Charts:**
- Campaign performance over time
- Department-wise vulnerability
- Scenario effectiveness

### 5.3 Creating Your First Campaign

**Step 1: Navigate to Campaigns**
- Click "Campaigns" in the sidebar
- Click "Create New Campaign"

**Step 2: Configure Campaign**
```
Name: Q1 2026 Phishing Test
Description: Testing employee awareness on password reset scams
Organization: TechCorp Solutions
```

**Step 3: Select Scenario**
- Choose from 10 pre-built scenarios
- Or create custom scenario

**Step 4: Select Recipients**
- Choose departments or specific users
- Preview recipient list

**Step 5: Schedule Campaign**
- Immediate: Send now
- Scheduled: Set date and time
- Recurring: Set interval

**Step 6: Review and Launch**
- Preview email content
- Test send to your email
- Launch campaign

---

## 6. User Roles and Permissions

### 6.1 Role Hierarchy

**Super Admin**
- Full system access
- Manage all organizations
- System configuration
- User management across organizations

**Organization Admin**
- Manage own organization
- Create/edit campaigns
- View all organization reports
- Manage organization users

**Security Analyst**
- View campaign results
- Generate reports
- Analyze user behavior
- Create campaigns (with approval)

**Department Manager**
- View department-specific reports
- Limited campaign creation
- User awareness tracking

**End User**
- Receive phishing simulations
- Access training materials
- View personal phishing history

### 6.2 Permission Matrix

| Feature | Super Admin | Org Admin | Analyst | Manager | User |
|---------|------------|-----------|---------|---------|------|
| Create Campaign | ✅ | ✅ | ✅ | ⚠️ | ❌ |
| Delete Campaign | ✅ | ✅ | ❌ | ❌ | ❌ |
| View Reports | ✅ | ✅ | ✅ | ⚠️ | ⚠️ |
| Manage Users | ✅ | ✅ | ❌ | ❌ | ❌ |
| System Config | ✅ | ❌ | ❌ | ❌ | ❌ |
| AI Analysis | ✅ | ✅ | ✅ | ❌ | ❌ |

⚠️ = Limited access

### 6.3 Creating Users

**Method 1: Web Interface**
1. Navigate to "Users" → "Add User"
2. Fill in details:
   - Full Name
   - Email Address
   - Department
   - Role
3. Click "Create User"
4. User receives welcome email with temporary password

**Method 2: Bulk Import**
1. Navigate to "Users" → "Import"
2. Download CSV template
3. Fill in user details
4. Upload CSV file
5. Review and confirm import

**Method 3: API**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/users/",
    headers={"Authorization": f"Bearer {token}"},
    json={
        "email": "john.doe@techcorp.com",
        "full_name": "John Doe",
        "department": "IT",
        "role": "analyst",
        "organization_id": 1
    }
)
```

---

## 7. Creating Phishing Campaigns

### 7.1 Campaign Types

**Awareness Training**
- Low-risk scenarios
- Educational focus
- Provides immediate feedback

**Vulnerability Assessment**
- Realistic attack scenarios
- Tracks behavioral patterns
- Risk scoring

**Compliance Testing**
- Regulatory requirement fulfillment
- Formal reporting
- Scheduled intervals

**Red Team Simulation**
- Advanced persistent threat (APT) simulation
- Multi-stage attacks
- Executive targeting

### 7.2 Pre-built Scenarios

**1. Password Reset Scam**
- Urgency: High
- Target: All users
- Success Rate: 35-45%

**2. IT Support Impersonation**
- Urgency: Medium
- Target: Non-technical users
- Success Rate: 25-35%

**3. CEO Fraud (Whaling)**
- Urgency: High
- Target: Finance department
- Success Rate: 15-25%

**4. Package Delivery Notification**
- Urgency: Low
- Target: All users
- Success Rate: 20-30%

**5. Cloud Storage Alert**
- Urgency: Medium
- Target: Remote workers
- Success Rate: 30-40%

**6. Payroll Document**
- Urgency: Medium
- Target: HR and employees
- Success Rate: 25-35%

**7. Security Alert Fake**
- Urgency: High
- Target: Security-conscious users
- Success Rate: 10-20%

**8. LinkedIn Connection**
- Urgency: Low
- Target: Sales and marketing
- Success Rate: 15-25%

**9. Invoice Payment Request**
- Urgency: High
- Target: Accounting department
- Success Rate: 20-30%

**10. Meeting Invitation**
- Urgency: Medium
- Target: Managers and executives
- Success Rate: 15-25%

### 7.3 Custom Scenario Creation

**Step 1: Navigate to Scenarios**
- Click "Scenarios" → "Create Custom"

**Step 2: Define Scenario Details**
```
Scenario Name: Annual Bonus Notification
Description: Fake bonus notification to test urgency response
Urgency Level: High
Difficulty: Medium
```

**Step 3: Email Template**
```html
Subject: 🎉 Your Annual Bonus is Ready!

Dear {{user.name}},

Great news! Your annual performance bonus of ${{random_amount}} 
has been approved and is ready for processing.

To receive your bonus, please verify your bank details by clicking 
the link below before {{deadline_date}}:

{{tracking_link}}

Best regards,
HR Department
```

**Step 4: Landing Page**
- Choose template or create custom HTML
- Add form fields (name, employee ID, bank details)
- Configure submit button behavior

**Step 5: Test Scenario**
- Send test email to your address
- Verify tracking links work
- Check landing page renders correctly

**Step 6: Save Scenario**
- Save for future campaigns

### 7.4 Campaign Scheduling

**Immediate Launch**
```python
{
    "campaign_name": "Q1 Phishing Test",
    "schedule_type": "immediate",
    "recipients": [1, 2, 3, 4, 5]
}
```

**Scheduled Launch**
```python
{
    "campaign_name": "Monthly Assessment",
    "schedule_type": "scheduled",
    "scheduled_date": "2026-02-15T09:00:00Z",
    "recipients": [/* user IDs */]
}
```

**Recurring Campaign**
```python
{
    "campaign_name": "Weekly Training",
    "schedule_type": "recurring",
    "recurrence_interval": "weekly",
    "recurrence_day": "monday",
    "recurrence_time": "09:00",
    "recipients": [/* user IDs */]
}
```

### 7.5 Recipient Selection

**Method 1: Select All**
- Targets entire organization

**Method 2: By Department**
- IT Department
- Finance
- HR
- Sales
- Marketing

**Method 3: By Risk Score**
- High Risk (score > 70)
- Medium Risk (score 40-70)
- Low Risk (score < 40)

**Method 4: Custom List**
- Upload CSV with email addresses
- Select specific users from table

---

## 8. Landing Page Management

### 8.1 Built-in Templates

**Template 1: Microsoft Login Page**
- Realistic Office 365 login
- Collects email and password
- Tracks form interaction time

**Template 2: Google Drive File**
- Fake file sharing page
- Tracks clicks and hover behavior
- Form submission tracking

**Template 3: Generic Corporate Form**
- Customizable branding
- Flexible form fields
- Support for file uploads

### 8.2 Creating Custom Landing Pages

**Step 1: Navigate to Landing Pages**
- Click "Landing Pages" → "Create New"

**Step 2: Choose Base Template**
- Blank canvas
- Clone existing template
- Import HTML/CSS

**Step 3: Customize Design**
```html
<!DOCTYPE html>
<html>
<head>
    <title>Secure Login</title>
    <style>
        body { font-family: Arial; background: #f5f5f5; }
        .login-box { 
            width: 400px; 
            margin: 100px auto; 
            background: white;
            padding: 30px;
            border-radius: 8px;
        }
    </style>
</head>
<body>
    <div class="login-box">
        <h2>Employee Portal Login</h2>
        <form id="phish-form">
            <input type="email" name="email" placeholder="Email" required>
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Login</button>
        </form>
    </div>
    
    <!-- PhishYou Tracking Script (auto-injected) -->
    <script src="/api/tracking/script"></script>
</body>
</html>
```

**Step 4: Add Tracking**
- PhishYou automatically injects tracking scripts
- Tracks: form focus, input time, hover, clicks, submissions

**Step 5: Preview and Test**
- Preview in different browsers
- Test form submission
- Verify tracking data appears in dashboard

**Step 6: Save Landing Page**
- Name and save for campaign use

### 8.3 Landing Page Analytics

**Metrics Tracked:**
- Page Load Time
- Time on Page
- Hover Events
- Form Field Interactions
- Submission Attempts
- Browser/Device Information
- Geographic Location (IP-based)

---

## 9. Email Configuration

### 9.1 SMTP Setup

**Gmail Configuration**
```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=youremail@gmail.com
SMTP_PASS=app-password-here
SMTP_FROM=youremail@gmail.com
```

**Outlook/Office 365**
```env
SMTP_HOST=smtp.office365.com
SMTP_PORT=587
SMTP_USER=youremail@company.com
SMTP_PASS=your-password
SMTP_FROM=youremail@company.com
```

**Custom SMTP Server**
```env
SMTP_HOST=mail.yourcompany.com
SMTP_PORT=587
SMTP_USER=phishing@yourcompany.com
SMTP_PASS=secure-password
SMTP_FROM=security-team@yourcompany.com
```

### 9.2 SendGrid Integration

**Step 1: Create SendGrid Account**
- Sign up at sendgrid.com
- Verify domain (optional but recommended)

**Step 2: Generate API Key**
- Settings → API Keys
- Create API Key with "Mail Send" permission

**Step 3: Configure PhishYou**
```env
EMAIL_PROVIDER=sendgrid
SENDGRID_API_KEY=SG.xxxxxxxxxxxxxxx
SENDGRID_FROM_EMAIL=noreply@yourdomain.com
SENDGRID_FROM_NAME=PhishYou Security Team
```

**Step 4: Verify Domain** (Optional)
- Add DNS records to your domain
- Improves email deliverability
- Reduces spam filtering

### 9.3 Email Deliverability Best Practices

**SPF Record**
```
v=spf1 include:_spf.google.com ~all
```

**DKIM Setup**
- Generate DKIM keys
- Add to DNS records
- Verify in email provider

**DMARC Policy**
```
v=DMARC1; p=none; rua=mailto:dmarc@yourdomain.com
```

**Warmup Strategy**
- Start with 50 emails/day
- Gradually increase over 2 weeks
- Monitor bounce rates
- Maintain list hygiene

---

## 10. Analytics and Reporting

### 10.1 Campaign Dashboard

**Overview Metrics:**
- **Emails Sent:** Total emails delivered
- **Opened:** Number of users who opened email (%)
- **Clicked:** Users who clicked phishing link (%)
- **Submitted:** Users who submitted data (%)
- **Reported:** Users who reported email (%)

**Timing Analysis:**
- **Average Time to Click:** How fast users click
- **Hesitation Detection:** Users who paused before clicking
- **Reading Pattern:** Time spent reading email

**Resistance Indicators:**
- **Email Client Checks:** Users who checked sender details
- **Tab Switching:** Users who verified in new tab
- **URL Hover:** Users who hovered over link before clicking

### 10.2 User Risk Scores

**Risk Calculation Formula:**
```
Risk Score = (
    click_weight * 30 +
    submit_weight * 50 +
    speed_factor * 10 +
    resistance_factor * 10
)

Where:
- click_weight: 1 if clicked, 0 otherwise
- submit_weight: 1 if submitted, 0 otherwise
- speed_factor: 1 / (time_to_click in minutes)
- resistance_factor: 1 - (resistance_indicators / total_possible)
```

**Risk Categories:**
- **Critical (80-100):** Immediate training required
- **High (60-79):** Targeted training recommended
- **Medium (40-59):** General awareness training
- **Low (20-39):** Maintain awareness
- **Minimal (0-19):** Exemplary security behavior

### 10.3 Report Generation

**Available Report Types:**

**1. Executive Summary**
- High-level overview
- Key metrics and trends
- Risk assessment
- Recommendations

**2. Detailed Campaign Report**
- Full campaign metrics
- User-by-user breakdown
- Timeline analysis
- Comparative analysis

**3. User Vulnerability Report**
- Individual risk scores
- Behavioral patterns
- Training recommendations
- Historical trends

**4. Department Comparison**
- Cross-department metrics
- Vulnerability hotspots
- Training effectiveness
- Budget allocation insights

**5. Compliance Report**
- Regulatory requirement fulfillment
- Audit trail
- Training completion rates
- Incident documentation

**Export Formats:**
- PDF (formatted report)
- Excel (data tables)
- CSV (raw data)
- JSON (API integration)

### 10.4 AI-Powered Insights

**Qwen AI Analysis:**

**Susceptibility Prediction**
```
Based on historical behavior, this user has:
- 73% likelihood of clicking phishing links
- Low resistance indicators
- Fast decision-making pattern
- Recommendation: Immediate security training
```

**Campaign Optimization**
```
Best time to send: Tuesday 10 AM
Most effective scenario: Password Reset
Expected click rate: 32-38%
Suggested follow-up: IT Support training module
```

**Trend Detection**
```
Alert: Finance department click rate increased by 15% 
this quarter. Potential causes:
1. New employees (3 added in Q1)
2. Increased workload stress
3. Recent genuine IT emails (confusion factor)
```

---

## 11. Advanced Features

### 11.1 Multi-Stage Campaigns

Create campaigns with multiple phases:

**Phase 1: Initial Email**
- Generic phishing attempt
- Measure baseline susceptibility

**Phase 2: Follow-up** (if clicked)
- More targeted attempt
- Analyze pattern changes

**Phase 3: Training** (if submitted)
- Immediate awareness training
- Track training completion

**Phase 4: Re-test** (after 2 weeks)
- Same scenario re-sent
- Measure improvement

### 11.2 A/B Testing

Test different approaches:

**Test Subject Lines:**
- Variant A: "Urgent: Password Reset Required"
- Variant B: "Security Alert: Unusual Activity"
- Measure open rates

**Test Urgency Levels:**
- Group A: Immediate action required
- Group B: Suggested action
- Compare click rates

**Test Landing Pages:**
- Template A: Microsoft Login
- Template B: Generic Form
- Analyze submission rates

### 11.3 Webhook Integration

Send campaign events to external systems:

**Configure Webhook:**
```json
{
    "webhook_url": "https://your-system.com/webhook",
    "events": [
        "email_sent",
        "email_opened",
        "link_clicked",
        "data_submitted",
        "campaign_completed"
    ],
    "authentication": {
        "type": "bearer",
        "token": "your-secret-token"
    }
}
```

**Webhook Payload Example:**
```json
{
    "event": "link_clicked",
    "timestamp": "2026-01-15T14:30:00Z",
    "campaign_id": 42,
    "user_email": "john.doe@techcorp.com",
    "metadata": {
        "time_since_sent": 120,
        "user_agent": "Mozilla/5.0...",
        "ip_address": "192.168.1.100"
    }
}
```

### 11.4 API Access

Full REST API for integrations:

**Authentication:**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@techcorp.com", "password": "Admin123!"}'
```

**Create Campaign:**
```bash
curl -X POST http://localhost:8000/api/campaigns/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "API Test Campaign",
    "scenario_id": 1,
    "recipients": [1, 2, 3],
    "schedule_type": "immediate"
  }'
```

**Get Analytics:**
```bash
curl -X GET http://localhost:8000/api/campaigns/42/analytics \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 12. Troubleshooting

### 12.1 Common Issues

**Problem: Emails Not Sending**

**Solution 1: Check SMTP Credentials**
```bash
# Test SMTP connection
python test_email.py
```

**Solution 2: Verify .env Configuration**
```env
EMAIL_ENABLED=true
EMAIL_PROVIDER=smtp
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
```

**Solution 3: Check Firewall Rules**
- Ensure port 587 (or 465) is not blocked
- Verify outbound SMTP traffic allowed

**Problem: Tracking Links Not Working**

**Solution: Verify Base URL**
```env
# In .env
BASE_URL=http://localhost:8000
# Or production domain
BASE_URL=https://phishyou.yourcompany.com
```

**Problem: Database Connection Error**

**Solution 1: Check DATABASE_URL**
```env
# SQLite (development)
DATABASE_URL=sqlite:///./phishyou.db

# PostgreSQL (production)
DATABASE_URL=postgresql://user:pass@localhost:5432/phishyou_db
```

**Solution 2: Run Migrations**
```bash
cd backend
alembic upgrade head
```

**Problem: AI Analysis Not Working**

**Solution: Verify API Key**
```env
ALIBABA_CLOUD_API_KEY=your-key-here
AI_ENABLED=true
```

**Problem: High Bounce Rate**

**Solutions:**
- Verify email list accuracy
- Check SPF/DKIM/DMARC records
- Warm up new sending domain
- Avoid spam trigger words

### 12.2 Log Files

**Backend Logs:**
```bash
tail -f backend/logs/phishyou.log
```

**Email Send Logs:**
```bash
grep "EMAIL_SENT" backend/logs/phishyou.log
```

**Error Logs:**
```bash
grep "ERROR" backend/logs/phishyou.log | tail -20
```

### 12.3 Database Maintenance

**Backup Database:**
```bash
# SQLite
cp backend/phishyou.db backend/backups/phishyou_backup_$(date +%Y%m%d).db

# PostgreSQL
pg_dump phishyou_production > backup_$(date +%Y%m%d).sql
```

**Clean Old Tracking Data:**
```sql
DELETE FROM tracking_events WHERE created_at < NOW() - INTERVAL '1 year';
```

**Optimize Database:**
```bash
# SQLite
sqlite3 phishyou.db "VACUUM;"

# PostgreSQL
psql -d phishyou_production -c "VACUUM ANALYZE;"
```

---

## 13. API Documentation

Full API documentation available at: **http://localhost:8000/docs**

### 13.1 Key Endpoints

**Authentication:**
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - Register new user
- `POST /api/auth/refresh` - Refresh token

**Campaigns:**
- `GET /api/campaigns/` - List campaigns
- `POST /api/campaigns/` - Create campaign
- `GET /api/campaigns/{id}` - Get campaign details
- `PUT /api/campaigns/{id}` - Update campaign
- `DELETE /api/campaigns/{id}` - Delete campaign

**Users:**
- `GET /api/users/` - List users
- `POST /api/users/` - Create user
- `GET /api/users/{id}` - Get user details
- `PUT /api/users/{id}` - Update user

**Analytics:**
- `GET /api/analytics/campaign/{id}` - Campaign analytics
- `GET /api/analytics/user/{id}` - User risk score
- `GET /api/analytics/organization/{id}` - Organization dashboard

**Emails:**
- `POST /api/email/send` - Send email
- `POST /api/email/test` - Send test email
- `GET /api/email/status` - Email service status

---

## 14. Security Best Practices

### 14.1 Password Policy

- Minimum 8 characters
- Require uppercase, lowercase, number, special character
- Password expiry: 90 days
- Previous password history: 5

### 14.2 Access Control

- Enable 2FA for admin accounts
- Review user permissions quarterly
- Disable inactive accounts after 60 days
- Log all administrative actions

### 14.3 Data Protection

- Encrypt database backups
- Secure .env files (never commit to Git)
- Use HTTPS in production
- Implement rate limiting

### 14.4 Phishing Campaign Ethics

- Get management approval before campaigns
- Notify legal/HR departments
- Never collect real passwords
- Provide immediate training after falling for simulation
- Never publicly shame employees

---

## 15. FAQ

**Q: Can PhishYou actually steal user passwords?**
A: No. PhishYou logs interactions but does not store actual passwords. All data submissions are sanitized.

**Q: How often should we run phishing simulations?**
A: Recommended: Monthly campaigns with varied scenarios.

**Q: What is a good click rate target?**
A: Industry average: 20-30%. Under 15% is excellent. Over 40% requires immediate training.

**Q: Can users be excluded from campaigns?**
A: Yes. Create exclusion lists for executives, IT staff, or recent training participants.

**Q: Does PhishYou work with multi-factor authentication?**
A: Yes. PhishYou can simulate MFA bypass attempts and test user awareness.

**Q: How is PhishYou different from real phishing?**
A: PhishYou never causes harm, provides immediate training, and is designed to educate, not exploit.

**Q: Can I customize the reporting templates?**
A: Yes. Reports are customizable with company branding and specific metrics.

**Q: What happens if a user reports a simulation?**
A: Great! That's the desired behavior. Users who report get positive feedback and reduced risk scores.

**Q: How long is campaign data retained?**
A: Default: 2 years. Configurable for compliance requirements.

**Q: Can PhishYou integrate with our LMS?**
A: Yes. API webhooks can trigger training modules in external Learning Management Systems.

---

## Appendix A: Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Create Campaign | `Ctrl + N` |
| Search | `Ctrl + K` |
| Dashboard | `Ctrl + D` |
| Reports | `Ctrl + R` |
| Settings | `Ctrl + ,` |
| Help | `F1` |

---

## Appendix B: Default Credentials

**Demo Organizations:**
- TechCorp Solutions: admin@techcorp.com / Admin123!
- FinanceBank Ltd: admin@finbank.com / Admin123!
- StartupInc: admin@startup.com / Admin123!

**Change these immediately in production!**

---

## Appendix C: Support

**Documentation:** https://docs.phishyou.com  
**GitHub Issues:** https://github.com/yourusername/PhishYou/issues  
**Email Support:** support@phishyou.com  
**Community Forum:** https://community.phishyou.com  

---

## Appendix D: License

PhishYou is released under the MIT License for educational purposes.

---

**Document Version:** 1.0.0  
**Last Updated:** January 2026  
**Author:** Kamil Omais  
**Institution:** Emerson University - BiSecT Department  
**Project:** Final Year Project (FYP)  

---

