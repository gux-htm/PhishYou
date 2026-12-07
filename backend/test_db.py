import asyncio
import asyncpg

async def test():
    try:
        conn = await asyncpg.connect('postgresql://phishyou:Giasou8lIyYDCdTClwJk2D-BrLLThIWxliuFqaJAAqw@db/phishyou')
        result = await conn.fetchval('SELECT 1')
        print(f'SUCCESS: {result}')
        await conn.close()
    except Exception as e:
        print(f'ERROR: {type(e).__name__}: {e}')

asyncio.run(test())
