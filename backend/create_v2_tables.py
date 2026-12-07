"""
Simple script to create v2 model tables in the database.
"""
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect

# Load environment
load_dotenv(Path(__file__).parent.parent / '.local.env')

# Get password and construct URL
password = os.getenv('POSTGRES_PASSWORD')
db_url = f'postgresql+psycopg://phishyou:{password}@localhost/phishyou'

print("=" * 70)
print("CREATING ENHANCED V2 MODEL TABLES")
print("=" * 70)
print(f"\n✅ Password loaded: {password[:10]}...")
print(f"✅ Database: phishyou@localhost")

# Import models
print(f"\n📦 Loading models...")
from models_v2 import Base

# Show tables to be created
print(f"\n📋 Tables to create:")
for table_name in Base.metadata.tables.keys():
    print(f"   - {table_name}")

# Create engine
print(f"\n🔧 Creating database engine...")
engine = create_engine(db_url, pool_pre_ping=True)

# Create all tables
print(f"\n🚀 Creating tables in database...")
try:
    Base.metadata.create_all(engine)
    print(f"✅ Tables created successfully!")
except Exception as e:
    print(f"❌ Error creating tables: {e}")
    exit(1)

# Verify tables were created
print(f"\n🔍 Verifying tables...")
inspector = inspect(engine)
all_tables = inspector.get_table_names()
v2_tables = [t for t in all_tables if '_v2' in t]

if v2_tables:
    print(f"\n✅ SUCCESS! Created {len(v2_tables)} v2 tables:")
    for table in sorted(v2_tables):
        # Get column count
        columns = inspector.get_columns(table)
        print(f"   ✅ {table} ({len(columns)} columns)")
else:
    print(f"\n⚠️  No v2 tables found in database")
    print(f"\nAll tables in database ({len(all_tables)}):")
    for table in sorted(all_tables):
        print(f"   - {table}")

print("\n" + "=" * 70)
print("MIGRATION COMPLETE")
print("=" * 70)
