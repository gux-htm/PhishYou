FROM node:24-alpine AS frontend
WORKDIR /build/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run typecheck && npm run build

FROM frontend AS e2e
RUN apk add --no-cache chromium
ENV PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH=/usr/bin/chromium-browser
CMD ["npm", "run", "test:e2e"]

FROM python:3.12-slim AS backend
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app/backend
COPY backend/requirements*.lock backend/requirements*.txt ./
RUN pip install --no-cache-dir -r requirements-runtime.lock && pip check
COPY backend/ ./

FROM backend AS detector-training
RUN pip install --no-cache-dir -r requirements-training.lock && pip check
CMD ["python", "-m", "detector.train"]

FROM backend AS test
RUN pip install --no-cache-dir -r requirements-test.lock && pip check
CMD ["python", "-m", "pytest", "-q"]

FROM backend AS runtime
COPY --from=frontend /build/frontend/dist /app/frontend/dist
RUN useradd --create-home training
USER training
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
