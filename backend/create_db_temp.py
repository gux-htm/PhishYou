import os
import sys

# Try to connect using different methods
connection_strings = [
    "postgresql+psycopg://postgres@localhost:5432/postgres",
    "postgresql+psycopg://postgres:@localhost:5432/postgres",
    "postgresql://postgres@localhost:5432/postgres",
]

print("Attempting to create database...")

for conn_str in connection_strings:
    try:
        print(f"\nTrying: {conn_str}")
        import psycopg
        conn = psycopg.connect(conn_str, autocommit=True)
        cur = conn.cursor()
        
        # Check if database exists
        cur.execute("SELECT 1 FROM pg_database WHERE datname='phishyou'")
        if cur.fetchone():
            print("✅ Database 'phishyou' already exists!")
        else:
            cur.execute("CREATE DATABASE phishyou")
            print("✅ Database 'phishyou' created successfully!")
        
        cur.close()
        conn.close()
        sys.exit(0)
    except Exception as e:
        print(f"❌ Failed: {e}")
        continue

print("\n⚠️  Could not create database with any connection method.")
print("Please set the correct PostgreSQL password.")
sys.exit(1)
