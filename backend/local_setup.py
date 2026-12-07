"""Generate local Compose secrets without overwriting existing configuration."""
import base64
import os
from pathlib import Path
import secrets


def main():
    destination = Path(__file__).resolve().parent.parent / '.local.env'
    if destination.exists():
        print('Existing .local.env preserved.')
        return
    password = secrets.token_urlsafe(32)
    encryption_key = base64.urlsafe_b64encode(os.urandom(32)).decode()
    descriptor = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, 'w', encoding='utf-8') as handle:
        handle.write(f'POSTGRES_PASSWORD={password}\nAI_ENCRYPTION_KEY={encryption_key}\n')
    print('Created ignored .local.env. Keep it private and back it up securely.')


if __name__ == '__main__':
    main()
