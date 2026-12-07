"""Safe local process/database readiness and metadata-only request logging."""
import json
import logging
from pathlib import Path
from time import perf_counter
from uuid import uuid4
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from starlette.responses import JSONResponse

logger = logging.getLogger('phishyou.requests')
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter('%(message)s'))
    logger.addHandler(handler)
logger.setLevel(logging.INFO)
logger.propagate = False


def readiness(engine):
    try:
        with engine.connect() as connection:
            applied = set(connection.execute(text('SELECT version_num FROM alembic_version')).scalars())
        config = Config(str(Path(__file__).resolve().parents[1] / 'alembic.ini'))
        expected = set(ScriptDirectory.from_config(config).get_heads())
        if applied != expected:
            return {'error': 'Database migrations are not current.'}, 503
    except SQLAlchemyError:
        return {'error': 'Database or migrations are not ready.'}, 503
    from detector.inference import ArtifactError, load_bundle
    try:
        load_bundle()
        detector = 'available'
    except ArtifactError:
        detector = 'unavailable'
    return {'status': 'ready', 'components': {'database': 'ready', 'schema': 'current', 'detector': detector}, 'degraded': detector == 'unavailable'}, 200


class RequestLogMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        request_id = str(uuid4())
        scope.setdefault('state', {})['request_id'] = request_id
        started, status, unexpected = False, 500, False
        before = perf_counter()
        async def safe_send(message):
            nonlocal started, status
            if message['type'] == 'http.response.start':
                started = True
                status = message['status']
                headers = [(k, v) for k, v in message.get('headers', []) if k.lower() != b'x-request-id']
                headers.append((b'x-request-id', request_id.encode('ascii')))
                message = {**message, 'headers': headers}
            await send(message)
        try:
            await self.app(scope, receive, safe_send)
        except Exception:
            unexpected = True
            if not started:
                response = JSONResponse({'error': 'Unexpected server error. Use the request ID for troubleshooting.'}, status_code=500,
                                        headers={'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', 'X-Frame-Options': 'DENY', 'Referrer-Policy': 'same-origin'})
                await response(scope, receive, safe_send)
            # Never re-raise private exception details into Uvicorn's traceback.
            # After a started streaming response the connection may be incomplete;
            # the sanitized event marks this failure for the operator.
        finally:
            route = scope.get('route')
            template = getattr(route, 'path', None) or '/<unmatched>'
            method = scope.get('method')
            if method not in ('GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS'):
                method = 'OTHER'
            category = 'unexpected' if unexpected else 'database_unavailable' if status == 503 else 'server_error' if status >= 500 else 'request_rejected' if status >= 400 else None
            logger.info(json.dumps({'request_id': request_id, 'route': template, 'method': method, 'status': status,
                                    'duration_ms': round((perf_counter() - before) * 1000, 2), 'error_category': category}, separators=(',', ':')))
