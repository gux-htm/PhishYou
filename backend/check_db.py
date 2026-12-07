from sqlalchemy import create_engine, text

engine = create_engine('postgresql+psycopg://phishyou:Giasou8lIyYDCdTClwJk2D-BrLLThIWxliuFqaJAAqw@db/phishyou')
conn = engine.connect()

print('=== Tables ===')
result = conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema='public'"))
for r in result:
    print(r[0])

print('\n=== Scenarios ===')
try:
    result = conn.execute(text('SELECT id, title, status FROM scenarios LIMIT 5'))
    for r in result:
        print(f'{r[0]}: {r[1]} - {r[2]}')
except Exception as e:
    print(f'Error: {e}')

print('\n=== Users ===')
try:
    result = conn.execute(text("SELECT id, email, role, is_active FROM users LIMIT 5"))
    for r in result:
        print(f'{r[0]}: {r[1]} - {r[2]} - {r[3]}')
except Exception as e:
    print(f'Error: {e}')

conn.close()
