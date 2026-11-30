# wanttokite API

FastAPI + SQLAlchemy 2 + Alembic op PostgreSQL (PostGIS + pgvector). Zie de README in de root voor de volledige uitleg.

```bash
uv sync
uv run alembic upgrade head
uv run python -m app.seed      # laadt data/seed/*.csv
uv run uvicorn app.main:app --reload
```
