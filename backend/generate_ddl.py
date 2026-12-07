"""Generate DDL SQL for v2 models."""
import sys
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.schema import CreateTable
from sqlalchemy.dialects import postgresql
from io import StringIO

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from models_v2 import Base

print("-- PhishYou V2 Models DDL")
print("-- Generated automatically from models_v2")
print("-- Run this in PostgreSQL to create all v2 tables\n")

# Collect all enum types
print("-- Step 1: Create ENUM types")
enums_seen = set()
for table in Base.metadata.tables.values():
    for column in table.columns:
        if hasattr(column.type, 'python_type') and hasattr(column.type.python_type, '__members__'):
            # It's an Enum type
            enum_name = column.type.name
            if enum_name not in enums_seen:
                enums_seen.add(enum_name)
                enum_type = column.type
                values = ', '.join(f"'{member}'" for member in enum_type.python_type.__members__.keys())
                print(f"CREATE TYPE {enum_name} AS ENUM ({values});")

print("\n-- Step 2: Create tables")
# Generate CREATE TABLE statements using PostgreSQL dialect
dialect = postgresql.dialect()
for table in Base.metadata.sorted_tables:
    print(f"\n-- Table: {table.name}")
    create_stmt = str(CreateTable(table).compile(dialect=dialect))
    print(create_stmt + ";")

print("\n-- End of DDL")
