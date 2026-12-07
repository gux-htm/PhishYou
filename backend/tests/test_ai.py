import json
from concurrent.futures import ThreadPoolExecutor

import httpx
import pytest
from sqlalchemy import select
from conftest import request
from core.database import SessionLocal
from models import AIRequest, AISettings
from providers import build_provider

DRAFT = {'subject': 'Fictional reference', 'body': 'Verify this fictional reference through the trusted directory.', 'lesson': 'Use an independent trusted contact before deciding.'}
CONFIG = {'enabled': True, 'provider': 'openrouter', 'model': 'fictional-test-model', 'api_key': 'test-only-not-a-real-key', 'daily_limit': 50, 'input_price': 2, 'output_price': 4}


def mock_provider(monkeypatch, provider, outcome):
    original_client = httpx.AsyncClient
    def respond(req):
        payload = json.loads(req.content)
        assert req.url.scheme == 'https'
        assert req.url.host in ('openrouter.ai', 'dashscope.aliyuncs.com')
        if outcome == 'timeout':
            raise httpx.ReadTimeout('test-only-not-a-real-key', request=req)
        if outcome == 'error':
            return httpx.Response(500, json={'error': {'message': 'test-only-not-a-real-key'}, 'message': 'test-only-not-a-real-key'})
        if outcome == 'malformed':
            return httpx.Response(200, json={'output': ['bad'], 'choices': [{'message': {'content': 'not-json'}}]})
        content = json.dumps(DRAFT)
        body = {'model': payload['model'], 'choices': [{'message': {'content': content}}]}
        if provider == 'qwen':
            body = {'output': {'text': content}}
        if outcome != 'missing_usage':
            body['usage'] = {'input_tokens': 100, 'output_tokens': 20}
        return httpx.Response(200, json=body)
    monkeypatch.setattr('services.ai_usage.build_provider', build_provider)
    monkeypatch.setattr('providers.httpx.AsyncClient', lambda **kwargs: original_client(transport=httpx.MockTransport(respond), **kwargs))


@pytest.mark.parametrize('provider', ['openrouter', 'qwen'])
@pytest.mark.parametrize('outcome', ['success', 'missing_usage', 'malformed', 'timeout', 'error'])
def test_provider_contracts_accounting_and_redaction(world, monkeypatch, provider, outcome):
    admin = world['login']()
    settings = request(admin, 'PUT', '/ai/config', json={**CONFIG, 'provider': provider})
    assert settings['api_key_set'] and 'api_key' not in settings and CONFIG['api_key'] not in json.dumps(settings)
    with SessionLocal() as db:
        assert db.scalar(select(AISettings)).encrypted_key != CONFIG['api_key']
    mock_provider(monkeypatch, provider, outcome)
    failed = outcome in ('malformed', 'timeout', 'error')
    response = request(admin, 'POST', '/ai/draft', 502 if failed else 200,
                       json={'objective': 'Independent verification', 'training_text': 'Fictional training reference only.'})
    assert CONFIG['api_key'] not in json.dumps(response)
    usage = request(admin, 'GET', '/usage')
    assert usage['request_count'] == 1
    row = usage['requests'][0]
    assert row['status'] == ('failed' if failed else 'success')
    assert row['latency_ms'] is not None
    if outcome == 'success':
        assert row['cost_basis'] == 'estimated' and row['cost_usd'] == pytest.approx(0.00028)
        assert response['status'] == 'draft_requires_review'
    else:
        assert row['cost_usd'] is None and usage['unknown_cost_requests'] == 1


def test_disabled_ai_and_tenant_setting_isolation(world):
    admin = world['login']()
    assert request(admin, 'GET', '/ai/status')['enabled'] is False
    request(admin, 'POST', '/ai/draft', 409, json={'objective': 'Verification', 'training_text': 'Fictional training only.'})
    request(admin, 'PUT', '/ai/config', json=CONFIG)
    beta = world['login']('admin', 'test-beta')
    settings = request(beta, 'GET', '/ai/status')
    assert not settings['enabled'] and not settings['api_key_set']
    assert request(beta, 'GET', '/usage')['request_count'] == 0


def test_quota_reservation_includes_tests_and_concurrent_calls(world, monkeypatch):
    admin = world['login']()
    request(admin, 'PUT', '/ai/config', json={**CONFIG, 'daily_limit': 1})
    mock_provider(monkeypatch, 'openrouter', 'success')
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: admin.post('/api/v1/ai/test-connection'), range(2)))
    assert sorted(r.status_code for r in results) == [200, 429]
    with SessionLocal() as db:
        assert len(list(db.scalars(select(AIRequest)))) == 1


def test_accounting_unknown_and_provider_reported():
    from services.ai_usage import accounting
    row = AIRequest(price_snapshot={'input': 2, 'output': 4}, cost_basis='unknown')
    accounting(row, {'prompt_tokens': 1.5, 'completion_tokens': float('inf')})
    assert row.input_tokens is None and row.output_tokens is None and row.cost_usd is None
    accounting(row, {'cost': 0.001})
    assert row.cost_usd == 0.001 and row.cost_basis == 'provider_reported'
