"""Explicit local provisioning, migrations, and maintenance. Never runs on startup."""
import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test-database', action='store_true', help='Use only the loopback Compose test database.')
    parser.add_argument('command', choices=['migrate', 'revision', 'seed-demo', 'ready-demo', 'create-org', 'maintain', 'import-ai', 'detector-init', 'detector-validate', 'backup', 'verify-backup', 'status'])
    parser.add_argument('--organization')
    parser.add_argument('--name')
    parser.add_argument('--admin-name', default='Organization administrator')
    parser.add_argument('--admin-email')
    parser.add_argument('--backup-file', help='Encrypted filename within private .local-backups storage.')
    args = parser.parse_args()
    if args.command in ('backup', 'verify-backup', 'status'):
        import json
        from operations import OperationError, backup, verify_backup, status
        try:
            if args.command == 'backup':
                result = backup(test=args.test_database)
            elif args.command == 'verify-backup':
                if not args.backup_file:
                    parser.error('--backup-file is required.')
                result = verify_backup(args.backup_file)
            else:
                result = status(test=args.test_database)
        except OperationError as exc:
            parser.error(str(exc))
        except (OSError, ValueError):
            parser.error('Operator command failed safely. Check Docker, private storage and backup integrity; primary data was not restored or repaired.')
        print(json.dumps(result, sort_keys=True))
        return
    if args.test_database:
        from dotenv import dotenv_values
        values = dotenv_values(ROOT.parent / '.local.env')
        password = values.get('POSTGRES_PASSWORD')
        if not password:
            parser.error('Run local_setup.py first.')
        os.environ['DATABASE_URL'] = f'postgresql+psycopg://phishyou:{password}@localhost:15432/phishyou_test'
        os.environ['LOCAL_DEVELOPMENT'] = 'true'
    if args.command == 'detector-validate':
        from detector.inference import ArtifactError, load_bundle
        try:
            bundle = load_bundle()
        except ArtifactError:
            parser.error('Packaged offline detector is missing or invalid.')
        print(f"Offline detector validated: {bundle['model.json']['version']}")
        return
    from alembic import command
    from alembic.config import Config
    config = Config(str(ROOT / 'alembic.ini'))
    if args.command == 'migrate':
        command.upgrade(config, 'head')
        print('Migrations applied.')
        return
    if args.command == 'revision':
        command.revision(config, message='training foundation', autogenerate=True)
        return
    from sqlalchemy import select
    from core.database import SessionLocal
    from core.security import lock_org
    from models import Organization, User
    from services.seed import seed_organization, provision_organization, provision_ready_demo
    if args.command == 'ready-demo':
        if not args.organization:
            parser.error('--organization demo-alpha is required for ready-demo.')
        try:
            with SessionLocal.begin() as db:
                result = provision_ready_demo(db, args.organization)
        except ValueError as exc:
            parser.error(str(exc))
        state = 'created as an unauthorized, unlaunched draft' if result['created'] else 'already provisioned; all existing state preserved'
        print(f"Fictional demo {state}. Campaign: {result['campaign_id']}")
        return
    with SessionLocal.begin() as db:
        if args.command == 'seed-demo':
            seed_organization(db, 'demo-alpha', 'Demo Alpha — Fictional organization')
            seed_organization(db, 'demo-beta', 'Demo Beta — Fictional organization')
            return
        if not args.organization:
            parser.error('--organization is required.')
        if args.command == 'create-org':
            import re
            if not re.fullmatch(r'[a-z0-9-]{3,80}', args.organization):
                parser.error('Use a 3–80 character lowercase organization slug.')
            from schemas import UserIn
            if not args.admin_email:
                parser.error('--admin-email is required for blank organization provisioning.')
            account = UserIn(name=args.admin_name, email=args.admin_email, role='admin')
            provision_organization(db, args.organization, args.name or args.organization, account.name, account.email)
            return
        org = db.scalar(select(Organization).where(Organization.slug == args.organization))
        actor = db.scalar(select(User).where(User.organization_id == org.id, User.role == 'admin', User.active.is_(True))) if org else None
        if not actor:
            parser.error('Organization with an active administrator not found.')
        lock_org(db, actor)
        if args.command == 'maintain':
            from services.retention import maintain
            print(maintain(db, actor))
        elif args.command == 'detector-init':
            from services.detector import initialize
            result = initialize(db, actor)
            print(f"Packaged synthetic evaluation saved idempotently: {result['id']}")
        else:
            from config import ConfigStore, TenantConfig
            from schemas import AIConfigIn
            legacy = ConfigStore().effective()
            TenantConfig(db, org.id).save(AIConfigIn(provider=legacy['provider'], model=legacy['model'], api_key=legacy['api_key'], enabled=False))
            from core.security import audit
            audit(db, actor, 'ai.legacy_imported')
            print('Provider settings imported into the selected organization. AI remains disabled.')


if __name__ == '__main__':
    main()
