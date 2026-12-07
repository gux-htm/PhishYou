import os
os.environ['POSTGRES_PASSWORD'] = 'Giasou8lIyYDCdTClwJk2D-BrLLThIWxliuFqaJAAqw'

from pathlib import Path
from sqlalchemy import create_engine, inspect

# Use docker internal hostname
db_url = 'postgresql+psycopg://phishyou:Giasou8lIyYDCdTClwJk2D-BrLLThIWxliuFqaJAAqw@db/phishyou'

print("=" * 70)
print("CREATING ENHANCED V2 MODEL TABLES")
print("=" * 70)
print(f"\n✅ Database: phishyou@db (Docker internal)")

# Import models
print(f"\n📦 Loading models...")
import sys
sys.path.insert(0, str(Path(__file__).parent))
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
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# Verify
print(f"\n🔍 Verifying tables...")
inspector = inspect(engine)
v2_tables = [t for t in inspector.get_table_names() if '_v2' in t]

if v2_tables:
    print(f"\n✅ SUCCESS! Created {len(v2_tables)} v2 tables:")
    for table in sorted(v2_tables):
        columns = inspector.get_columns(table)
        print(f"   ✅ {table} ({len(columns)} columns)")
else:
    print(f"\n⚠️  No v2 tables found")

print("\n" + "=" * 70)
