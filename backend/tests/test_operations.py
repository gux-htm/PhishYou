"""No plaintext dumps, primary restore targets or private log fields."""
from io import BytesIO
import json
from types import SimpleNamespace
from uuid import UUID
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError
from conftest import request
from core import monitoring
from detector import inference
from main import app
import operations as ops


def metadata():
    return {'format': 1, 'database': 'phishyou_test', 'preservation': {'counts': {'users': 2}}}


def encrypted(data=b'PGDMP' + b'fictional' * 2000):
    output = BytesIO(); key = b'k' * 32
    ops.encrypt_stream(BytesIO(data), output, key, metadata())
    output.seek(0)
    return output, key, data


def test_authenticated_stream_checksum_round_trip():
    stream, key, data = encrypted()
    assert ops.inspect_backup(stream, key) == metadata()
    destination = BytesIO(); stream.seek(0)
    assert ops.inspect_backup(stream, key, destination) == metadata()
    assert destination.getvalue() == data
    assert data not in stream.getvalue()


@pytest.mark.parametrize('fault', ['key', 'header', 'ciphertext', 'truncated', 'empty'])
def test_corruption_wrong_keys_and_interrupted_streams(fault):
    stream, key, _ = encrypted(); raw = bytearray(stream.getvalue())
    if fault == 'key': key = b'z' * 32
    elif fault == 'header': raw[len(ops.MAGIC) + 6] ^= 1
    elif fault == 'ciphertext': raw[-100] ^= 1
    elif fault == 'truncated': raw = raw[:-20]
    else: raw = b''
    with pytest.raises(ops.OperationError):
        ops.inspect_backup(BytesIO(raw), key)


def test_unsafe_backup_paths_and_primary_restore_targets_are_refused():
    for name in ('../primary.pybackup', 'C:\\backup.pybackup', 'dump.sql', '/tmp/example.pybackup'):
        with pytest.raises(ops.OperationError): ops.private_file(name)
    with pytest.raises(ops.OperationError): ops.SQLPipe('db', 'phishyou_restore_test', 'phishyou')
    with pytest.raises(ops.OperationError): ops.SQLPipe('restore-db', 'phishyou', 'restore_operator')


def test_authenticate_before_any_restore_command(monkeypatch):
    monkeypatch.setattr(ops, 'private_storage', lambda: b'z' * 32)
    stream, _, _ = encrypted()
    class FakePath:
        def open(self, mode): return BytesIO(stream.getvalue())
    monkeypatch.setattr(ops, 'private_file', lambda name: FakePath())
    monkeypatch.setattr(ops, 'compose', lambda *args, **kwargs: pytest.fail('Restore started before authentication'))
    with pytest.raises(ops.OperationError): ops.verify_backup('test.pybackup')


def test_private_storage_protects_existing_key_without_replacement(tmp_path, monkeypatch):
    monkeypatch.setattr(ops, 'PRIVATE', tmp_path / 'private')
    first = ops.private_storage(); assert len(first) == 32
    assert ops.private_storage() == first
    (ops.PRIVATE / 'backup.key').write_bytes(b'invalid')
    with pytest.raises(ops.OperationError): ops.private_storage()
    assert (ops.PRIVATE / 'backup.key').read_bytes() == b'invalid'


def test_liveness_readiness_and_compatibility_are_public():
    with TestClient(app) as client:
        assert request(client, 'GET', '/live') == {'status': 'alive'}
        ready = request(client, 'GET', '/ready')
        assert ready['status'] == 'ready' and ready['components']['schema'] == 'current'
        assert request(client, 'GET', '/health') == {'status': 'ready'}
        assert 'organization' not in str(ready) and 'password' not in str(ready)


def test_detector_absence_is_degraded_not_core_failure(monkeypatch):
    def fail(): raise inference.ArtifactError('private-path')
    monkeypatch.setattr(inference, 'load_bundle', fail)
    with TestClient(app) as client:
        ready = request(client, 'GET', '/ready')
        assert ready['degraded'] and ready['components']['detector'] == 'unavailable'
        assert request(client, 'GET', '/health')['status'] == 'ready'


def test_readiness_database_outage_and_schema_mismatch():
    class Engine:
        def connect(self): raise SQLAlchemyError('password-private')
    payload, status = monitoring.readiness(Engine())
    assert status == 503 and 'password-private' not in str(payload)
    class Connection:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def execute(self, query): return SimpleNamespace(scalars=lambda: ['old'])
    payload, status = monitoring.readiness(SimpleNamespace(connect=lambda: Connection()))
    assert status == 503 and 'old' not in str(payload)


def test_sanitized_request_logging_and_unexpected_error(monkeypatch):
    records = []
    monkeypatch.setattr(monitoring.logger, 'info', lambda value: records.append(json.loads(value)))
    local = FastAPI()
    @local.post('/private/{id}')
    def fail(id: str): raise RuntimeError('password-cookie-SQL-private')
    local.add_middleware(monitoring.RequestLogMiddleware)
    with TestClient(local) as client:
        response = client.post('/private/concrete-user-id?token=secret-query', json={'password': 'secret-body'}, headers={'Cookie': 'private-cookie', 'X-Request-ID': 'untrusted'})
    assert response.status_code == 500 and 'password-cookie' not in response.text
    event = records[-1]
    assert event['route'] == '/private/{id}' and event['error_category'] == 'unexpected'
    assert str(UUID(event['request_id'])) == response.headers['X-Request-ID']
    assert event['request_id'] != 'untrusted'
    assert set(event) == {'route', 'request_id', 'method', 'status', 'duration_ms', 'error_category'}
    assert not any(s in json.dumps(event) for s in ('concrete-user-id', 'secret-query', 'secret-body', 'private-cookie', 'SQL-private'))
