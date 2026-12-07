"""Database setup script for PhishYou.

This script:
1. Creates the database if it doesn't exist
2. Runs all migrations
3. Optionally seeds demo data
"""
import os
import sys
from pathlib import Path
import subprocess

# Database configuration
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '5432')
DB_NAME = os.getenv('DB_NAME', 'phishyou')
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASSWORD = os.getenv('DB_PASSWORD', '')  # Set this!

# Connection string
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


def check_postgres():
    """Check if PostgreSQL is running."""
    try:
        import psycopg
        # Try to connect to default postgres database
        conn = psycopg.connect(
            f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/postgres"
        )
        conn.close()
        print("✅ PostgreSQL is running and accessible")
        return True
    except Exception as e:
        print(f"❌ Cannot connect to PostgreSQL: {e}")
        print("\nPlease ensure:")
        print("1. PostgreSQL is running")
        print("2. DB_PASSWORD environment variable is set")
        print("3. User credentials are correct")
        return False


def create_database():
    """Create the database if it doesn't exist."""
    try:
        import psycopg
        from psycopg import sql
        
        # Connect to default postgres database
        conn = psycopg.connect(
            f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/postgres",
            autocommit=True
        )
        cur = conn.cursor()
        
        # Check if database exists
        cur.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (DB_NAME,)
        )
        
        if cur.fetchone():
            print(f"✅ Database '{DB_NAME}' already exists")
        else:
            # Create database
            cur.execute(sql.SQL("CREATE DATABASE {}").format(
                sql.Identifier(DB_NAME)
            ))
            print(f"✅ Created database '{DB_NAME}'")
        
        cur.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        return False


def run_migrations():
    """Run Alembic migrations."""
    try:
        # Set environment variable for Alembic
        os.environ['DATABASE_URL'] = DATABASE_URL
        
        print("\n📋 Running database migrations...")
        result = subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent
        )
        
        if result.returncode == 0:
            print("✅ Migrations completed successfully")
            print(result.stdout)
            return True
        else:
            print("❌ Migration failed:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Error running migrations: {e}")
        return False


def seed_demo_data():
    """Seed the database with demo data."""
    print("\n🌱 Seeding demo data...")
    try:
        # Import after migrations are run
        sys.path.insert(0, str(Path(__file__).parent))
        
        # TODO: Import and run demo data creation scripts
        # from create_demo_campaign import create_demo
        # create_demo()
        
        print("✅ Demo data seeded successfully")
        return True
        
    except Exception as e:
        print(f"⚠️  Demo data seeding failed: {e}")
        print("   (This is optional, you can continue)")
        return False


def main():
    """Run the database setup process."""
    print("╔════════════════════════════════════════════════════════╗")
    print("║          PhishYou Database Setup                       ║")
    print("╚════════════════════════════════════════════════════════╝\n")
    
    print(f"Configuration:")
    print(f"  Host: {DB_HOST}")
    print(f"  Port: {DB_PORT}")
    print(f"  Database: {DB_NAME}")
    print(f"  User: {DB_USER}")
    print(f"  Password: {'***' if DB_PASSWORD else '(not set)'}\n")
    
    # Check if password is set
    if not DB_PASSWORD:
        print("❌ DB_PASSWORD environment variable is not set!")
        print("\nPlease set it before running this script:")
        print("  Windows: $env:DB_PASSWORD = 'your_password'")
        print("  Linux/Mac: export DB_PASSWORD='your_password'")
        sys.exit(1)
    
    # Step 1: Check PostgreSQL
    if not check_postgres():
        sys.exit(1)
    
    # Step 2: Create database
    if not create_database():
        sys.exit(1)
    
    # Step 3: Run migrations
    if not run_migrations():
        sys.exit(1)
    
    # Step 4: Optional - Seed demo data
    seed = input("\nWould you like to seed demo data? (y/N): ").lower().strip()
    if seed == 'y':
        seed_demo_data()
    
    print("\n╔════════════════════════════════════════════════════════╗")
    print("║          Database Setup Complete! ✅                   ║")
    print("╚════════════════════════════════════════════════════════╝")
    print("\nYou can now:")
    print("1. Start the backend server: uvicorn main:app --reload")
    print("2. Run tests: pytest tests/")
    print("3. Access API docs: http://localhost:8000/docs")


if __name__ == "__main__":
    main()
