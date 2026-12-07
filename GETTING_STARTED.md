# PhishYou - Getting Started Guide

**Welcome to PhishYou!** This guide will help you set up and run the security awareness training platform.

---

## 📋 Prerequisites

### Required Software
- ✅ Python 3.14+ (installed)
- ✅ PostgreSQL 18+ (installed and running)
- ✅ Node.js 18+ (for frontend development)
- ✅ Git (for version control)

### Optional
- SendGrid API key (for production email sending)
- OpenAI API key (for AI content generation)

---

## 🚀 Quick Start (5 Minutes)

### 1. Set Up Environment Variables

Create a `.env` file in the `backend` directory:

```bash
# Database Configuration
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/phishyou
DB_PASSWORD=your_password

# Email Configuration (Optional - runs in demo mode without it)
SENDGRID_API_KEY=SG.your-sendgrid-key-here
EMAIL_FROM=noreply@yourcompany.com

# AI Configuration (Optional)
OPENAI_API_KEY=sk-your-openai-key-here
AI_ENABLED=false

# Security
SECRET_KEY=your-secret-key-here-generate-with-openssl

# Environment
ENVIRONMENT=development
```

### 2. Install Backend Dependencies

```bash
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows
# or
source .venv/bin/activate    # Linux/Mac

pip install -r requirements.txt
```

### 3. Set Up Database

```bash
# Set your PostgreSQL password
$env:DB_PASSWORD = "your_password"  # Windows PowerShell
# or
export DB_PASSWORD="your_password"   # Linux/Mac

# Run the setup script
python setup_database.py
```

This will:
- Create the `phishyou` database
- Run all migrations
- Optionally seed demo data

### 4. Start the Backend Server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Access the Application

- **API Documentation**: http://localhost:8000/docs
- **Backend API**: http://localhost:8000/api/v1
- **Health Check**: http://localhost:8000/api/v1/health

---

## 📚 Detailed Setup

### Database Setup (Manual)

If you prefer manual database setup:

```sql
-- Connect to PostgreSQL
psql -U postgres

-- Create database
CREATE DATABASE phishyou;

-- Connect to new database
\c phishyou

-- Run migrations
-- (From backend directory)
python -m alembic upgrade head
```

### Running Migrations

```bash
# Check current migration status
python -m alembic current

# Upgrade to latest
python -m alembic upgrade head

# Downgrade one version
python -m alembic downgrade -1

# Show migration history
python -m alembic history
```

### Creating Demo Data

```bash
# Create demo organization and users
python create_test_user.py

# Create demo campaigns
python create_demo_campaign.py

# Create demo scenarios
python create_demo_scenario.py
```

---

## 🧪 Testing

### Run All Tests

```bash
cd backend
pytest tests/ -v
```

### Run Specific Test Files

```bash
# Email tests
pytest tests/test_email.py -v

# Campaign tests
pytest tests/test_operations.py -v

# Security tests
pytest tests/test_security.py -v
```

### Run with Coverage

```bash
pytest tests/ --cov=services --cov=routers --cov-report=html
```

View coverage report: `htmlcov/index.html`

---

## 🎨 Frontend Development

### Setup (Coming Soon)

```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at http://localhost:5173

### Build for Production

```bash
npm run build
```

Built files will be in `frontend/dist/`

---

## 📧 Email System Configuration

### Demo Mode (Default)

No configuration needed! The system logs emails but doesn't actually send them.

```python
# Check email status
GET http://localhost:8000/api/v1/email/status

Response:
{
  "enabled": false,
  "demo_mode": true,
  "from_email": "noreply@phishyou.local",
  "provider": "Demo"
}
```

### Production Mode (SendGrid)

1. **Get SendGrid API Key**
   - Sign up at https://sendgrid.com
   - Create API key with "Mail Send" permissions
   - Add key to `.env`: `SENDGRID_API_KEY=SG.your-key`

2. **Configure Sender Email**
   - Verify your domain in SendGrid
   - Set in `.env`: `EMAIL_FROM=noreply@yourcompany.com`

3. **Restart Server**
   ```bash
   uvicorn main:app --reload
   ```

4. **Verify**
   ```bash
   GET http://localhost:8000/api/v1/email/status
   ```

---

## 🔐 Authentication Setup

### Create Admin User

```bash
python create_test_user.py
```

This creates:
- Organization: "Demo Organization"
- Admin User: admin@phishyou.local / admin123
- Staff User: staff@phishyou.local / staff123

### Login

```bash
POST http://localhost:8000/api/v1/auth/login
Content-Type: application/json

{
  "email": "admin@phishyou.local",
  "password": "admin123"
}
```

Response includes:
- `token`: Use in Authorization header
- `csrf_token`: Include in X-CSRF-Token header

### Using Authentication

```bash
GET http://localhost:8000/api/v1/campaigns
Authorization: Bearer your-token-here
X-CSRF-Token: your-csrf-token-here
```

---

## 🎯 Creating Your First Campaign

### 1. Create a Scenario

```bash
POST http://localhost:8000/api/v1/scenarios
Authorization: Bearer {token}
Content-Type: application/json

{
  "title": "Office 365 Password Reset",
  "objective": "credential_harvesting",
  "difficulty": "easy",
  "suspicious": true,
  "verification_required": true,
  "variants": {
    "email": {
      "subject": "Action Required: Reset Your Password",
      "body": "Your password will expire in 24 hours..."
    },
    "landing": {
      "template": "office365",
      "collect_credentials": true
    }
  }
}
```

### 2. Create a Campaign

```bash
POST http://localhost:8000/api/v1/campaigns
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "Q1 Security Training",
  "due_at": "2025-03-31T23:59:59Z",
  "scenario_ids": ["scenario-id-from-step-1"]
}
```

### 3. Assign Users

```bash
POST http://localhost:8000/api/v1/campaigns/{campaign_id}/assignments
Authorization: Bearer {token}
Content-Type: application/json

{
  "user_ids": ["user-id-1", "user-id-2", "user-id-3"]
}
```

### 4. Launch Campaign

```bash
POST http://localhost:8000/api/v1/campaigns/{campaign_id}/launch
Authorization: Bearer {token}
```

Emails will be sent to all assigned users!

---

## 📊 Monitoring and Analytics

### Campaign Statistics

```bash
GET http://localhost:8000/api/v1/campaigns/{campaign_id}/stats
Authorization: Bearer {token}
```

### Email Statistics

```bash
GET http://localhost:8000/api/v1/email/campaign/{campaign_id}/stats
Authorization: Bearer {token}
```

### Timing Analysis

```bash
GET http://localhost:8000/api/v1/tracking/campaign/{campaign_id}/timing-stats
Authorization: Bearer {token}
```

### User Reports

```bash
GET http://localhost:8000/api/v1/reports/user/{user_id}
Authorization: Bearer {token}
```

---

## 🐛 Troubleshooting

### Database Connection Error

**Error:** `connection failed: fe_sendauth: no password supplied`

**Solution:**
```bash
# Set DB_PASSWORD environment variable
$env:DB_PASSWORD = "your_password"
```

### Migration Error

**Error:** `Can't locate revision identified by...`

**Solution:**
```bash
# Reset to base and re-run
python -m alembic downgrade base
python -m alembic upgrade head
```

### Email Not Sending

**Check:**
1. Is `SENDGRID_API_KEY` set correctly?
2. Is email verified in SendGrid?
3. Check logs: `tail -f logs/phishyou.log`

**Test in demo mode first:**
```python
# Should show demo_mode: true
GET http://localhost:8000/api/v1/email/status
```

### Import Errors

**Error:** `No module named 'some_module'`

**Solution:**
```bash
# Ensure virtual environment is activated
.venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

---

## 🔧 Development Workflow

### 1. Create Feature Branch

```bash
git checkout -b feature/my-new-feature
```

### 2. Make Changes

- Write code
- Write tests
- Update documentation

### 3. Run Tests

```bash
pytest tests/ -v
```

### 4. Check Code Quality

```bash
# Format code
black .

# Lint
flake8 .

# Type check
mypy .
```

### 5. Commit and Push

```bash
git add .
git commit -m "Add my new feature"
git push origin feature/my-new-feature
```

### 6. Create Pull Request

- Go to GitHub/GitLab
- Create PR from feature branch to main
- Wait for review and CI/CD checks

---

## 📦 Deployment

### Docker Deployment (Recommended)

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### Manual Deployment

1. **Set up production server** (Ubuntu 22.04+)

2. **Install dependencies**
   ```bash
   sudo apt update
   sudo apt install python3.14 postgresql nginx
   ```

3. **Clone repository**
   ```bash
   git clone https://github.com/yourorg/phishyou.git
   cd phishyou/backend
   ```

4. **Set up environment**
   ```bash
   python3.14 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

5. **Configure environment variables**
   ```bash
   cp .env.example .env
   nano .env  # Edit with production values
   ```

6. **Run migrations**
   ```bash
   python -m alembic upgrade head
   ```

7. **Set up systemd service**
   ```bash
   sudo cp deployment/phishyou.service /etc/systemd/system/
   sudo systemctl enable phishyou
   sudo systemctl start phishyou
   ```

8. **Configure Nginx**
   ```bash
   sudo cp deployment/nginx.conf /etc/nginx/sites-available/phishyou
   sudo ln -s /etc/nginx/sites-available/phishyou /etc/nginx/sites-enabled/
   sudo systemctl reload nginx
   ```

---

## 🔒 Security Considerations

### Production Checklist

- [ ] Change default admin password
- [ ] Set strong `SECRET_KEY`
- [ ] Enable HTTPS with valid SSL certificate
- [ ] Configure firewall (allow only 443, 22)
- [ ] Set up regular database backups
- [ ] Enable audit logging
- [ ] Configure rate limiting
- [ ] Set up monitoring and alerts
- [ ] Review and update dependencies regularly
- [ ] Configure SPF/DKIM/DMARC for email domain

---

## 📞 Support

### Documentation
- **Full Documentation**: See `/docs` directory
- **API Reference**: http://localhost:8000/docs
- **Specifications**: See `*.md` files in root directory

### Common Commands Cheat Sheet

```bash
# Start backend
uvicorn main:app --reload

# Run tests
pytest tests/ -v

# Check database
python -m alembic current

# Create migration
python -m alembic revision -m "description"

# Run migration
python -m alembic upgrade head

# Format code
black .

# Start PostgreSQL
sudo systemctl start postgresql  # Linux
# or check services on Windows

# View logs
tail -f logs/phishyou.log
```

---

## 🎓 Next Steps

1. ✅ Complete database setup
2. ✅ Create admin user
3. ✅ Create first campaign
4. ✅ Test email system
5. ☐ Build frontend dashboard
6. ☐ Deploy to production
7. ☐ Configure monitoring
8. ☐ Launch pilot program

---

## 🌟 Features Overview

### Current Features (Backend)
- ✅ Email system with SendGrid integration
- ✅ Timing analysis and anomaly detection
- ✅ Resistance signal detection
- ✅ Campaign management
- ✅ Scenario library
- ✅ User management
- ✅ Organization isolation
- ✅ Audit logging
- ✅ AI content generation (optional)
- ✅ Phishing detector

### Coming Soon (Frontend)
- ☐ Admin dashboard
- ☐ Campaign management UI
- ☐ Real-time analytics
- ☐ User portal
- ☐ Training modules
- ☐ Certificate system

---

**You're ready to go!** 🚀

If you encounter any issues, check the troubleshooting section or review the detailed documentation in the `/docs` directory.
