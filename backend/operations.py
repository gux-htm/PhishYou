"""Operator-only encrypted backup, disposable restore verification and safe status.

This host helper uses Docker's PostgreSQL 17 clients. No plaintext dump is written,
no password/key is printed, and no restore into the primary database is exposed.
"""
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import hmac
import json
import os
from pathlib import Path
import queue
import re
import secrets
import struct
import subprocess
import threading
import time
import urllib.error
import urllib.request
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

ROOT = Path(__file__).resolve().parent.parent
PRIVATE = ROOT / '.local-backups'
MAGIC = b'PHISHYOU-BACKUP-1\n'
CHUNK = 1024 * 1024


class OperationError(RuntimeError):
    pass


def compose(*args, env=None, capture=True):
    result = subprocess.run(['docker', 'compose', '--env-file', str(ROOT / '.local.env'), *args], cwd=ROOT,
                            env=env, stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, timeout=180)
    if result.returncode:
        raise OperationError('Docker operation failed. Check Docker and local container readiness.')
    return result.stdout or b''


def protect(path):
    """Fail closed; protect only this private workspace path, never OS settings."""
    if path.is_symlink() or getattr(path.lstat(), 'st_file_attributes', 0) & 0x400:
        raise OperationError('Private storage cannot be a link or reparse point.')
    if os.name != 'nt':
        path.chmod(0o700 if path.is_dir() else 0o600)
        if path.stat().st_mode & 0o077:
            raise OperationError('Private storage permissions could not be established.')
        return
    # Grant only operator, SYSTEM and Administrators, removing all other ACEs.
    # Paths and SIDs pass as environment values, never embedded into a shell script.
    result = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-File', str(ROOT / 'backend' / 'protect_backup.ps1')],
                            env={**os.environ, 'PHISHYOU_PRIVATE_PATH': str(path)}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    if result.returncode:
        raise OperationError(f'Private Windows ACL could not be established (helper status {result.returncode}); refusing backup access.')


def private_storage():
    if PRIVATE.exists() and (PRIVATE.is_symlink() or not PRIVATE.is_dir()):
        raise OperationError('Unsafe private backup directory.')
    PRIVATE.mkdir(mode=0o700, exist_ok=True)
    protect(PRIVATE)
    key_path = PRIVATE / 'backup.key'
    if not key_path.exists():
        with key_path.open('xb') as stream:
            stream.write(secrets.token_bytes(32))
            stream.flush(); os.fsync(stream.fileno())
    protect(key_path)
    key = key_path.read_bytes()
    if len(key) != 32:
        raise OperationError('Backup key is invalid; never replace an existing key automatically.')
    return key


def private_file(name):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{1,100}\.pybackup', name):
        raise OperationError('Use a backup filename within .local-backups, not an external path.')
    path = PRIVATE / name
    if path.exists():
        protect(path)
    return path


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf8')


class SQLPipe:
    """One read-only snapshot connection; SQL results never enter logs."""
    def __init__(self, service, database, user):
        allowed = {('db', 'phishyou', 'phishyou'), ('test-db', 'phishyou_test', 'phishyou'), ('restore-db', 'phishyou_restore_test', 'restore_operator')}
        if (service, database, user) not in allowed:
            raise OperationError('Database target is not an approved local target.')
        self.process = subprocess.Popen(['docker', 'compose', '--env-file', str(ROOT / '.local.env'), 'exec', '-T', service,
                                         'psql', '-X', '-qAt', '-v', 'ON_ERROR_STOP=1', '-U', user, '-d', database],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.lines = queue.Queue()
        def read():
            for line in self.process.stdout:
                self.lines.put(line)
            self.lines.put(None)
        threading.Thread(target=read, daemon=True).start()

    def query(self, sql):
        marker = secrets.token_hex(24)
        try:
            self.process.stdin.write((sql + ";\nSELECT '" + marker + "';\n").encode('utf8'))
            self.process.stdin.flush()
            while True:
                raw = self.lines.get(timeout=120)
                if raw is None:
                    raise OperationError('Snapshot query failed.')
                line = raw.decode('utf8').rstrip('\r\n')
                if line == marker:
                    return
                yield line
        except (OSError, queue.Empty, UnicodeError) as exc:
            raise OperationError('Snapshot query failed or timed out.') from exc

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
        try:
            self.process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.process.kill(); self.process.wait()
        for stream in (self.process.stdin, self.process.stdout):
            stream.close()


@contextmanager
def connection(service, database, user):
    pipe = SQLPipe(service, database, user)
    try:
        yield pipe
    finally:
        pipe.close()


def preservation(pipe, key):
    tables = list(pipe.query("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename"))
    if any(not re.fullmatch(r'[a-z_][a-z0-9_]*', t) for t in tables):
        raise OperationError('Unexpected schema identifiers.')
    counts, fingerprints = {}, {}
    fingerprint_key = hmac.digest(key, b'phishyou-preservation-v1', 'sha256')
    for table in tables:
        mac = hmac.new(fingerprint_key, digestmod='sha256'); count = 0
        for row in pipe.query(f'SELECT to_jsonb(t)::text FROM public."{table}" t ORDER BY to_jsonb(t)::text'):
            raw = encode(json.loads(row))
            mac.update(struct.pack('>Q', len(raw))); mac.update(raw); count += 1
        counts[table] = count; fingerprints[table] = mac.hexdigest()
    columns = list(pipe.query("SELECT jsonb_build_array(table_name,column_name,data_type,is_nullable,column_default)::text FROM information_schema.columns WHERE table_schema='public' ORDER BY table_name,ordinal_position"))
    constraints = list(pipe.query("SELECT jsonb_build_array(c.relname,con.conname,pg_get_constraintdef(con.oid))::text FROM pg_constraint con JOIN pg_class c ON con.conrelid=c.oid JOIN pg_namespace n ON c.relnamespace=n.oid WHERE n.nspname='public' ORDER BY c.relname,con.conname"))
    indexes = list(pipe.query("SELECT jsonb_build_array(tablename,indexname,indexdef)::text FROM pg_indexes WHERE schemaname='public' ORDER BY tablename,indexname"))
    revisions = list(pipe.query('SELECT version_num FROM alembic_version ORDER BY version_num')) if 'alembic_version' in tables else []
    return {'schema_revision': revisions, 'schema_digest': hashlib.sha256(encode([columns, constraints, indexes])).hexdigest(),
            'counts': counts, 'fingerprints': fingerprints}


def encrypt_stream(source, destination, key, metadata):
    nonce = secrets.token_bytes(12)
    header = encode(metadata)
    if len(header) > 262144:
        raise OperationError('Backup metadata exceeds safe limit.')
    prefix = MAGIC + struct.pack('>I', len(header)) + header + nonce
    encryptor = Cipher(algorithms.AES(key), modes.GCM(nonce)).encryptor()
    encryptor.authenticate_additional_data(prefix)
    destination.write(prefix)
    checksum = hashlib.sha256(); size = 0
    while chunk := source.read(CHUNK):
        checksum.update(chunk); size += len(chunk)
        destination.write(encryptor.update(chunk))
    trailer = encode({'sha256': checksum.hexdigest(), 'size': size})
    destination.write(encryptor.update(trailer + struct.pack('>I', len(trailer))))
    destination.write(encryptor.finalize()); destination.write(encryptor.tag)


def inspect_backup(stream, key, consumer=None):
    """Authenticate/checksum a full pass before any caller starts restoration."""
    total = stream.seek(0, 2); stream.seek(0)
    if stream.read(len(MAGIC)) != MAGIC:
        raise OperationError('Invalid backup format.')
    size_raw = stream.read(4)
    if len(size_raw) != 4:
        raise OperationError('Truncated backup.')
    size = struct.unpack('>I', size_raw)[0]
    if not 1 <= size <= 262144:
        raise OperationError('Invalid backup metadata size.')
    header = stream.read(size); nonce = stream.read(12)
    start = stream.tell()
    if len(header) != size or len(nonce) != 12 or total - start < 16:
        raise OperationError('Truncated backup.')
    stream.seek(total - 16); tag = stream.read(16); stream.seek(start)
    decryptor = Cipher(algorithms.AES(key), modes.GCM(nonce, tag)).decryptor()
    decryptor.authenticate_additional_data(MAGIC + size_raw + header + nonce)
    remaining = total - start - 16
    tail = b''; checksum = hashlib.sha256(); plain_size = 0
    # Retain bounded trailing metadata, streaming all dump bytes only to memory
    # hashes on validation pass, or to pg_restore on a later authenticated pass.
    while remaining:
        chunk = stream.read(min(CHUNK, remaining))
        if not chunk:
            raise OperationError('Interrupted encrypted stream.')
        remaining -= len(chunk); tail += decryptor.update(chunk)
        if len(tail) > 4096:
            data, tail = tail[:-4096], tail[-4096:]
            checksum.update(data); plain_size += len(data)
            if consumer:
                consumer.write(data)
    try:
        tail += decryptor.finalize()
        trailer_size = struct.unpack('>I', tail[-4:])[0]
        if not 1 <= trailer_size <= 1024 or len(tail) < trailer_size + 4:
            raise OperationError('Invalid authenticated trailer.')
        data = tail[:-trailer_size - 4]
        checksum.update(data); plain_size += len(data)
        trailer = json.loads(tail[-trailer_size - 4:-4])
        if trailer != {'sha256': checksum.hexdigest(), 'size': plain_size}:
            raise OperationError('Backup checksum mismatch.')
        metadata = json.loads(header)
        if metadata.get('format') != 1 or metadata.get('database') not in ('phishyou', 'phishyou_test') or not isinstance(metadata.get('preservation'), dict):
            raise OperationError('Invalid authenticated manifest.')
        if consumer:
            consumer.write(data); consumer.flush()
        return metadata
    except OperationError:
        raise
    except Exception as exc:
        raise OperationError('Backup authentication failed. Wrong key, corruption or interruption.') from exc


def backup(test=False):
    key = private_storage()
    service, database = ('test-db', 'phishyou_test') if test else ('db', 'phishyou')
    filename = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ-') + secrets.token_hex(4) + '.pybackup'
    path = private_file(filename)
    with connection(service, database, 'phishyou') as pipe:
        list(pipe.query('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY'))
        snapshot = list(pipe.query('SELECT pg_export_snapshot()'))[0]
        if not re.fullmatch(r'[A-Fa-f0-9-]+', snapshot):
            raise OperationError('Invalid exported snapshot.')
        summary = preservation(pipe, key)
        metadata = {'format': 1, 'database': database, 'created_at': datetime.now(timezone.utc).isoformat(), 'preservation': summary}
        dump = subprocess.Popen(['docker', 'compose', '--env-file', str(ROOT / '.local.env'), 'exec', '-T', service, 'pg_dump',
                                 '-U', 'phishyou', '-d', database, '--format=custom', '--no-owner', '--no-acl', '--snapshot=' + snapshot],
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        try:
            with path.open('xb') as output:
                protect(path)
                encrypt_stream(dump.stdout, output, key, metadata)
                output.flush(); os.fsync(output.fileno())
            if dump.wait(timeout=120):
                raise OperationError('Database dump failed; partial encrypted backup retained, not accepted.')
            with path.open('rb') as encrypted:
                inspect_backup(encrypted, key)
        finally:
            if dump.poll() is None:
                dump.kill(); dump.wait()
            dump.stdout.close()
    return {'backup': filename, 'status': 'encrypted-and-authenticated', 'restore_verified': False}


def verify_backup(filename):
    key = private_storage(); path = private_file(filename)
    with path.open('rb') as encrypted:
        metadata = inspect_backup(encrypted, key)  # no restore until authentication succeeds
        env = {**os.environ, 'RESTORE_TEST_PASSWORD': secrets.token_urlsafe(36)}
        if compose('--profile', 'restore', 'ps', '--all', '-q', 'restore-db').strip():
            raise OperationError('Disposable restore container already exists. Stop/remove it explicitly before verification.')
        compose('--profile', 'restore', 'up', '-d', 'restore-db', env=env, capture=False)
        try:
            for _ in range(45):
                try:
                    compose('exec', '-T', 'restore-db', 'pg_isready', '-U', 'restore_operator', '-d', 'phishyou_restore_test')
                    break
                except OperationError:
                    time.sleep(1)
            else:
                raise OperationError('Disposable restore instance did not become ready.')
            container_id = compose('--profile', 'restore', 'ps', '-q', 'restore-db').decode().strip()
            result = subprocess.run(['docker', 'inspect', container_id], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30)
            details = json.loads(result.stdout)[0]
            if details['HostConfig']['NetworkMode'] != 'none' or details['HostConfig'].get('PortBindings') or any(m.get('Type') != 'tmpfs' for m in details.get('Mounts', [])):
                raise OperationError('Restore target isolation failed; refusing restoration.')
            restore = subprocess.Popen(['docker', 'compose', '--env-file', str(ROOT / '.local.env'), 'exec', '-T', 'restore-db',
                                        'pg_restore', '-U', 'restore_operator', '-d', 'phishyou_restore_test', '--single-transaction', '--exit-on-error', '--no-owner', '--no-acl'],
                                       stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                encrypted.seek(0); inspect_backup(encrypted, key, restore.stdin)
                restore.stdin.close()
                if restore.wait(timeout=180):
                    raise OperationError('Transactional disposable restore failed.')
            finally:
                if restore.poll() is None:
                    restore.kill(); restore.wait()
            with connection('restore-db', 'phishyou_restore_test', 'restore_operator') as pipe:
                list(pipe.query('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY'))
                restored = preservation(pipe, key)
            if restored != metadata['preservation']:
                raise OperationError('Restored schema, counts or keyed preservation checks differ.')
            return {'backup': filename, 'status': 'restore-verified', 'schema_revision': restored['schema_revision'], 'tables_checked': len(restored['counts'])}
        finally:
            # No backup/key deletion. Removing only this explicitly disposable
            # container discards its private tmpfs; no primary volume is touched.
            compose('--profile', 'restore', 'stop', 'restore-db', capture=False)
            compose('--profile', 'restore', 'rm', '-f', 'restore-db', capture=False)


def status(test=False):
    port = 18000 if test else 8000
    results = {'target': 'test' if test else 'primary', 'containers': [], 'live': 'unreachable', 'ready': 'unreachable', 'detector': 'unknown'}
    try:
        raw = compose('--profile', 'test', 'ps', '--format', 'json')
        lines = raw.decode().splitlines()
        rows = json.loads(raw) if raw.strip().startswith(b'[') else [json.loads(line) for line in lines if line]
        results['containers'] = [{k: row.get(k) for k in ('Service', 'State', 'Health')} for row in rows]
    except (OperationError, ValueError):
        results['docker'] = 'unavailable'
    for endpoint in ('live', 'ready'):
        try:
            with urllib.request.urlopen(f'http://127.0.0.1:{port}/api/v1/{endpoint}', timeout=5) as response:
                data = json.load(response)
            results[endpoint] = data.get('status', 'unknown')
            if endpoint == 'ready':
                results['detector'] = data.get('components', {}).get('detector', 'unknown')
        except (OSError, ValueError, urllib.error.URLError):
            pass
    return results
