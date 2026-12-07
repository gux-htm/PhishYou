# PhishYou Quick Reference Card

## 🚀 Quick Start Commands

### Setup Database
```bash
cd d:\Alpha\PhishYou\backend
.venv\Scripts\Activate.ps1
$env:DB_PASSWORD = "your_password"
python setup_database.py
```

### Start Backend
```bash
cd backend
.venv\Scripts\Activate.ps1
uvicorn main:app --reload
```

### Run Tests
```bash
pytest tests/ -v
pytest tests/test_email.py -v
```

---

## 📡 API Endpoints (Quick Reference)

### Email System
```
POST   /api/v1/email/send              Send single email
POST   /api/v1/email/send-bulk         Send bulk emails
GET    /api/v1/email/queue/pending     Get pending queue
GET    /api/v1/email/campaign/{id}/stats  Campaign stats
POST   /api/v1/email/track/open/{id}  Track email open
POST   /api/v1/email/track/click/{id} Track email click
GET    /api/v1/email/status            Email service status
```

### Tracking System
```
POST   /api/v1/tracking/timing         Store timing data
POST   /api/v1/tracking/interaction    Store interactions
GET    /api/v1/tracking/baseline/{user_id}  User baseline
GET    /api/v1/tracking/campaign/{id}/timing-stats  Stats
GET    /api/v1/tracking/assignment/{id}/resistance  Resistance
```

### Landing Pages
```
GET    /land?sid={session}&mid={message}  Landing page
POST   /simulate/submit                   Form submission
GET    /simulate/educate                  Education page
GET    /simulate/report                   Report suspicious
GET    /track/pixel/{message_id}.png      Tracking pixel
```

### Authentication
```
POST   /api/v1/auth/login    Login
POST   /api/v1/auth/logout   Logout
GET    /api/v1/auth/me       Current user
```

---

## 🗄️ Database Commands

### Migrations
```bash
# Check status
python -m alembic current

# Upgrade to latest
python -m alembic upgrade head

# Downgrade one version
python -m alembic downgrade -1

# Create new migration
python -m alembic revision -m "description"

# View history
python -m alembic history
```

### Direct SQL
```bash
# Connect to database
psql -U postgres -d phishyou

# Common queries
SELECT * FROM organizations;
SELECT * FROM users;
SELECT * FROM campaigns;
SELECT * FROM email_queue WHERE status = 'pending';
SELECT * FROM email_tracking WHERE event_type = 'opened';
```

---

## 📂 File Locations

### Backend Core
```
backend/
├── services/
│   ├── email_service.py          Email operations
│   ├── timing_analysis.py        Timing algorithms
│   └── resistance_detection.py   Resistance detection
├── routers/
│   ├── email.py                  Email API
│   ├── tracking.py               Tracking API
│   └── landing.py                Landing pages
├── templates/
│   ├── office365_login.html      Office 365 template
│   └── google_login.html         Google template
└── static/js/
    └── timing_tracker.js         Tracking library
```

### Documentation
```
docs/
├── TIMING_PATTERN_DETECTION.md    Timing specs
├── RESISTANCE_SIGNALS.md          Resistance specs
├── EMAIL_SPOOFING.md              Email specs
├── DATA_FLOW_DIAGRAM.md           Data flows
├── IMPLEMENTATION_ROADMAP.md      Roadmap
├── GETTING_STARTED.md             Setup guide
└── SESSION_COMPLETE.md            Status report
```

---

## 🔑 Environment Variables

Create `.env` file in `backend/`:

```bash
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/phishyou
DB_PASSWORD=your_password

# Email (optional - demo mode without it)
SENDGRID_API_KEY=SG.your-key-here
EMAIL_FROM=noreply@yourcompany.com

# AI (optional)
OPENAI_API_KEY=sk-your-key-here
AI_ENABLED=false

# Security
SECRET_KEY=generate-with-openssl-rand-hex-32

# Environment
ENVIRONMENT=development
DEBUG=true
```

---

## 🧪 Testing Quick Reference

### Run Specific Tests
```bash
# Email tests
pytest tests/test_email.py -v

# With output
pytest tests/test_email.py -v -s

# Single test
pytest tests/test_email.py::TestEmailService::test_send_email -v

# Coverage
pytest tests/ --cov=services --cov=routers
```

### Manual API Testing
```bash
# Check API status
curl http://localhost:8000/api/v1/health

# Email status
curl http://localhost:8000/api/v1/email/status

# Test landing page
curl http://localhost:8000/land?sid=test&mid=test
```

---

## 📊 Useful URLs

```
API Documentation:    http://localhost:8000/docs
Alternative Docs:     http://localhost:8000/redoc
Health Check:         http://localhost:8000/api/v1/health
Email Status:         http://localhost:8000/api/v1/email/status
Test Landing Page:    http://localhost:8000/land?sid=test&mid=test
```

---

## 🐛 Common Issues & Fixes

### Database Connection Failed
```bash
# Check PostgreSQL is running
Get-Service postgresql*

# Set password
$env:DB_PASSWORD = "your_password"

# Test connection
psql -U postgres -d phishyou
```

### Module Not Found
```bash
# Activate virtual environment
.venv\Scripts\Activate.ps1

# Reinstall
pip install -r requirements.txt
```

### Migration Error
```bash
# Reset and re-run
python -m alembic downgrade base
python -m alembic upgrade head
```

### Port Already in Use
```bash
# Kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <pid> /F

# Or use different port
uvicorn main:app --reload --port 8001
```

---

## 📝 Git Workflow

```bash
# Start feature
git checkout -b feature/name

# Commit changes
git add .
git commit -m "Description"
git push origin feature/name

# Update from main
git checkout main
git pull
git checkout feature/name
git merge main
```

---

## 🔧 Development Tools

### Code Formatting
```bash
# Format code
black .

# Check style
flake8 .

# Type checking
mypy .
```

### Database Tools
```bash
# Backup
pg_dump -U postgres phishyou > backup.sql

# Restore
psql -U postgres phishyou < backup.sql

# Reset database
dropdb -U postgres phishyou
createdb -U postgres phishyou
python -m alembic upgrade head
```

---

## 🎯 Demo Data Creation

```bash
# Create test users
python create_test_user.py

# Create demo campaign
python create_demo_campaign.py

# Create scenarios
python create_demo_scenario.py
```

**Default Admin:**
- Email: admin@phishyou.local
- Password: admin123

**Default Staff:**
- Email: staff@phishyou.local  
- Password: staff123

---

## 📊 Monitoring

### Check Logs
```bash
# Backend logs
tail -f logs/phishyou.log

# Database logs
tail -f /var/log/postgresql/postgresql-18-main.log

# System logs (Windows)
Get-EventLog -LogName Application -Source PhishYou
```

### Check Status
```bash
# API health
curl http://localhost:8000/api/v1/health

# Database connection
python check_db.py

# Queue depth
psql -U postgres -d phishyou -c "SELECT COUNT(*) FROM email_queue WHERE status='pending';"
```

---

## 🚀 Deployment Quick Commands

### Docker
```bash
# Build
docker-compose build

# Start
docker-compose up -d

# Stop
docker-compose down

# Logs
docker-compose logs -f backend
```

### Manual Deployment
```bash
# Start service
sudo systemctl start phishyou

# Check status
sudo systemctl status phishyou

# View logs
sudo journalctl -u phishyou -f

# Restart
sudo systemctl restart phishyou
```

---

## 📞 Support Checklist

Before asking for help:
- [ ] Check logs for errors
- [ ] Verify environment variables are set
- [ ] Ensure database is running
- [ ] Try restarting the service
- [ ] Check if ports are available
- [ ] Review recent changes in git
- [ ] Test with minimal configuration

---

## 🎓 Learning Resources

- **API Docs**: http://localhost:8000/docs
- **Specifications**: `/docs/*.md` files
- **Code Examples**: `tests/*.py` files
- **Architecture**: `DATA_FLOW_DIAGRAM.md`
- **Setup Guide**: `GETTING_STARTED.md`

---

**Last Updated**: January 2025  
**Version**: 0.4.0  
**Status**: Development

For detailed information, see `GETTING_STARTED.md`
