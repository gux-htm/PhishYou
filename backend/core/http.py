"""Bound HTTP request bodies, including chunked requests without Content-Length."""
from starlette.responses import JSONResponse


class BodyLimitMiddleware:
    def __init__(self, app, limit=512000):
        self.app, self.limit = app, limit

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        headers = dict(scope['headers'])
        try:
            declared = int(headers.get(b'content-length', b'0'))
        except ValueError:
            return await JSONResponse({'error': 'Invalid content length.'}, status_code=400)(scope, receive, send)
        if declared < 0 or declared > self.limit:
            return await JSONResponse({'error': 'Request too large or invalid.'}, status_code=413)(scope, receive, send)
        chunks, total = [], 0
        while True:
            event = await receive()
            if event['type'] == 'http.disconnect':
                return
            chunk = event.get('body', b'')
            total += len(chunk)
            if total > self.limit:
                return await JSONResponse({'error': 'Request too large.'}, status_code=413)(scope, receive, send)
            chunks.append(chunk)
            if not event.get('more_body', False):
                break
        delivered = False
        async def bounded_receive():
            nonlocal delivered
            if not delivered:
                delivered = True
                return {'type': 'http.request', 'body': b''.join(chunks), 'more_body': False}
            return await receive()
        await self.app(scope, bounded_receive, send)
