FROM python:3.12-slim

WORKDIR /app
COPY apps/api/pyproject.toml .
COPY apps/api/app ./app
RUN pip install --no-cache-dir .
COPY apps/api/alembic.ini .
COPY apps/api/migrations ./migrations
COPY data/seed /data/seed

EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
