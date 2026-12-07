import asyncio
import asyncpg
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

async def test_db():
    database_url = "postgresql+psycopg://phishyou:Giasou8lIyYDCdTClwJk2D-BrLLThIWxliuFqaJAAqw@db/phishyou"
    try:
        engine = create_async_engine(database_url)
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            value = result.scalar()
            print(f"Connection successful: {value}")
    except Exception as e:
        print(f"Connection error: {type(e).__name__}: {e}")
    finally:
        await engine.dispose()

asyncio.run(test_db())
