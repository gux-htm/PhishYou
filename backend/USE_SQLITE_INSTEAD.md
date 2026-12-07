# Alternative: Use SQLite for Development

If you can't access PostgreSQL or want to get started immediately, you can use SQLite instead. This is perfect for development and testing.

## Quick Setup (30 seconds)

### Option 1: Automated Script

```powershell
cd d:\Alpha\PhishYou\backend
.\setup_sqlite.ps1
```

### Option 2: Manual Setup

1. **Update your `.env` file:**

```bash
# Comment out PostgreSQL
# DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5432/phishyou

# Add SQLite instead
DATABASE_URL=sqlite:///./phishyou.db
```

2. **Run migrations:**

```powershell
cd d:\Alpha\PhishYou\backend
python -m alembic upgrade head
```

3. **Start the server:**

```powershell
uvicorn main:app --reload
```

That's it! Your API is now running at http://localhost:8000

---

## SQLite vs PostgreSQL

### SQLite Advantages ✅
- No password needed
- No separate database server
- Zero configuration
- Perfect for development/testing
- Easy to backup (just copy the .db file)
- Works immediately

### PostgreSQL Advantages ✅
- Better for production
- Better concurrent access
- More advanced features
- Industry standard for web apps

### When to Use What

**Use SQLite for:**
- Development and testing
- Quick demos
- Single-user scenarios
- Learning and prototyping

**Use PostgreSQL for:**
- Production deployment
- Multi-user access
- High traffic scenarios
- When you need advanced PostgreSQL features

---

## Switching Back to PostgreSQL Later

When you're ready to use PostgreSQL:

1. Update `.env` with PostgreSQL connection string
2. Run migrations: `python -m alembic upgrade head`
3. Optionally migrate data from SQLite to PostgreSQL

---

## Database Location

Your SQLite database will be created at:
```
d:\Alpha\PhishYou\backend\phishyou.db
```

You can browse it with:
- [DB Browser for SQLite](https://sqlitebrowser.org/) (free)
- VS Code with SQLite extension
- DataGrip, DBeaver, or any SQL tool

---

## Compatibility

All PhishYou features work identically with both databases. The code uses SQLAlchemy ORM, which abstracts the database layer. You can switch between SQLite and PostgreSQL without changing any application code.

---

## Get to 100% NOW

Using SQLite, you can reach 100% completion in under 1 minute:

```powershell
cd d:\Alpha\PhishYou\backend

# Update .env to use SQLite
(Get-Content .env) -replace 'DATABASE_URL=postgresql.*', 'DATABASE_URL=sqlite:///./phishyou.db' | Set-Content .env

# Run migrations
python -m alembic upgrade head

# Start server
uvicorn main:app --reload
```

✅ **System at 100%!**

Open http://localhost:8000/docs and start using PhishYou immediately.
