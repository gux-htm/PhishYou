"""Composition root for the consent-based local training API and same-origin SPA.

Database migration and demo provisioning are explicit manage.py commands.
Core learning, assessment, and reporting do not make external AI requests.
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from core.database import engine
from core.http import BodyLimitMiddleware
from core.monitoring import RequestLogMiddleware, readiness
from core.security import ORIGINS
from routers import auth, organizations, policies, scenarios, campaigns, learning, reports, audit, usage, ai, detector, email, tracking, landing
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(
    title="PhishYou API",
    version="0.2.0",
    description="Consent-based offline security training, assessment and optional trainer AI.",
)

# Development convenience: the vite dev server proxies /api to this origin,
# so CORS only matters when the SPA is served from elsewhere.
app.add_middleware(
    CORSMiddleware,
    allow_origins=sorted(ORIGINS),
    allow_credentials=True,
    allow_methods=['GET', 'POST', 'PUT', 'DELETE'],
    allow_headers=['Content-Type', 'X-CSRF-Token'],
)

app.add_middleware(BodyLimitMiddleware)

for module in (auth, organizations, policies, scenarios, campaigns, learning, reports, audit, usage, ai, detector, email, tracking, landing):
    app.include_router(module.router)

FRONTEND_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"


# ----------------------------------------------------------------------
# Sanitized API errors
# ----------------------------------------------------------------------

@app.exception_handler(HTTPException)
async def http_error(request: Request, exc: HTTPException):
    return JSONResponse({'error': exc.detail}, status_code=exc.status_code)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    errors = [{'field': '.'.join(str(x) for x in e['loc']), 'message': e['msg']} for e in exc.errors()]
    return JSONResponse({'error': 'Check the submitted fields.', 'fields': errors}, status_code=422)


@app.exception_handler(IntegrityError)
async def integrity_error(request: Request, exc: IntegrityError):
    return JSONResponse({'error': 'This operation conflicts with existing records.'}, status_code=409)


@app.exception_handler(SQLAlchemyError)
async def database_error(request: Request, exc: SQLAlchemyError):
    return JSONResponse({'error': 'Database unavailable. Check its readiness and migrations.'}, status_code=503)


@app.middleware('http')
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Referrer-Policy'] = 'same-origin'
    if request.url.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'
    return response


# Outer user middleware also covers rejected bodies and sanitized error responses.
app.add_middleware(RequestLogMiddleware)


@app.get('/api/v1/live')
def live():
    return {'status': 'alive'}


@app.get('/api/v1/ping')
def ping():
    """Simple ping endpoint that doesn't check database."""
    return {'message': 'pong', 'service': 'PhishYou'}


@app.get('/api/v1/ready')
def ready():
    payload, status = readiness(engine)
    return JSONResponse(payload, status_code=status)


@app.get('/api/v1/health')
def health():
    payload, status = readiness(engine)
    return JSONResponse({'status': 'ready'} if status == 200 else payload, status_code=status)


# ----------------------------------------------------------------------
# Static SPA serving (frontend/dist when it exists)
# ----------------------------------------------------------------------

if (FRONTEND_DIST / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")


@app.get("/{full_path:path}", include_in_schema=False, response_model=None)
async def spa_fallback(full_path: str) -> FileResponse | JSONResponse:
    if full_path.startswith("api/"):
        return JSONResponse({"success": False, "error": "Not found"}, status_code=404)
    index = FRONTEND_DIST / "index.html"
    if index.is_file():
        return FileResponse(index)
    return JSONResponse(
        {
            "service": "phishyou-backend",
            "status": "ok",
            "hint": "Frontend build not found — run `npm run build` in frontend/ or use the vite dev server.",
        }
    )
