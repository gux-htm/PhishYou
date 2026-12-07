# PhishYou - Manual Database Setup Guide

## ⚠️ Issue: Password Authentication Failed

The automated setup couldn't connect to PostgreSQL because the password in the configuration doesn't match your actual PostgreSQL password.

---

## 🔧 Quick Fix (3 Steps)

### Step 1: Find Your PostgreSQL Password

You need to know the password for the `postgres` user. If you don't remember it, you can reset it:

**Option A: If you know the password**
- Skip to Step 2

**Option B: Reset the password**
1. Open pgAdmin 4 (should be installed with PostgreSQL)
2. Connect to your server
3. Right-click on "Login/Group Roles" → "postgres"
4. Go to "Definition" tab
5. Set a new password
6. Click "Save"

---

### Step 2: Update the .env File

1. Open: `d:\Alpha\PhishYou\backend\.env`

2. Find this line:
   ```
   DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/phishyou
   ```

3. Change `postgres:postgres` to `postgres:YOUR_ACTUAL_PASSWORD`:
   ```
   DATABASE_URL=postgresql+psycopg://postgres:YOUR_ACTUAL_PASSWORD@localhost:5432/phishyou
   ```

4. Also update this line:
   ```
   DB_PASSWORD=YOUR_ACTUAL_PASSWORD
   ```

5. Save the file

---

### Step 3: Run the Setup

Open PowerShell and run:

```powershell
cd d:\Alpha\PhishYou\backend
.\.venv\Scripts\Activate.ps1
$env:DATABASE_URL = "postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/phishyou"
python setup_database.py
```

**Or run migrations directly:**

```powershell
python -m alembic upgrade head
```

---

## 🎯 Alternative: Use psql Command Line

If you prefer using psql directly:

```powershell
# 1. Create database
psql -U postgres
# Enter your password when prompted
CREATE DATABASE phishyou;
\q

# 2. Run migrations
cd d:\Alpha\PhishYou\backend
.\.venv\Scripts\Activate.ps1
$env:DATABASE_URL = "postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/phishyou"
python -m alembic upgrade head
```

---

## ✅ Verify Setup

After successful setup, verify with:

```powershell
# Check tables were created
psql -U postgres -d phishyou -c "\dt"
```

You should see tables like:
- organizations
- users
- campaigns
- scenarios
- email_queue ⭐ (new)
- email_tracking ⭐ (new)
- timing_events ⭐ (new)
- And many more...

---

## 🚀 Start the Backend

Once database is set up:

```powershell
cd d:\Alpha\PhishYou\backend
.\.venv\Scripts\Activate.ps1
uvicorn main:app --reload
```

Then visit: **http://localhost:8000/docs**

---

## 🐛 Troubleshooting

### Error: "database phishyou does not exist"

Create it manually:
```sql
psql -U postgres
CREATE DATABASE phishyou;
\q
```

### Error: "role postgres does not exist"

Use a different user:
```
DATABASE_URL=postgresql+psycopg://YOUR_USERNAME:YOUR_PASSWORD@localhost:5432/phishyou
```

### Error: "could not connect to server"

Check if PostgreSQL is running:
```powershell
Get-Service postgresql*
```

If not running:
```powershell
Start-Service postgresql-x64-18
```

---

## 📋 What Gets Created

When migrations run successfully, you'll have:

**Core Tables:**
- organizations (multi-tenancy)
- users (authentication)
- departments (organization structure)
- auth_sessions (login sessions)

**Campaign Tables:**
- campaigns (phishing campaigns)
- scenarios (phishing templates)
- assignments (user assignments)
- campaign_items (campaign scenarios)

**Email Tables:** ⭐ NEW
- email_queue (outbound emails)
- email_tracking (open/click tracking)

**Tracking Tables:** ⭐ NEW
- timing_events (behavioral timing data)
- timing_baselines (normal behavior baselines)
- resistance_signals (resistance detection)

**Learning Tables:**
- policies (security policies)
- exercises (training exercises)
- action_events (user actions)
- consent_records (user consent)

**AI Tables:**
- ai_settings (AI configuration)
- ai_requests (AI usage logs)

**Audit Tables:**
- audit_events (system audit log)

**Total:** 20+ tables ready for production use!

---

## 💡 Quick Test After Setup

```powershell
# Test database connection
cd d:\Alpha\PhishYou\backend
.\.venv\Scripts\Activate.ps1
python -c "from core.database import engine; print('✅ Database connected!' if engine.connect() else '❌ Failed')"
```

---

## 🎉 Once Setup is Complete

You can:
1. ✅ Start the backend server
2. ✅ Create campaigns via API
3. ✅ Send phishing emails
4. ✅ Track user behavior
5. ✅ Generate analytics

**Next step**: See `GETTING_STARTED.md` for how to use the system!

---

**Need Help?**
- Check PostgreSQL is running: `Get-Service postgresql*`
- Check password in pgAdmin 4
- Review `QUICK_REFERENCE.md` for commands
- Check logs in `d:\Alpha\PhishYou\backend\logs\`
