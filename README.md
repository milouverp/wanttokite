# wanttokite

An international platform for comparing kitesurf trips and discovering spots by season,
conditions, and rider level.

## Architecture

```text
                         ┌───────────────────────────────┐
                         │ apps/web · Next.js App Router │
                         │ TypeScript · Tailwind CSS     │
                         └──────────────┬────────────────┘
                                        │ HTTP
                         ┌──────────────▼────────────────┐
                         │ apps/api · FastAPI             │
                         │ SQLAlchemy · Alembic           │
                         └──────────────┬────────────────┘
                                        │
                         ┌──────────────▼────────────────┐
                         │ PostgreSQL · PostGIS · pgvector│
                         └───────────────────────────────┘

     packages/scrapers ──┐   packages/rating ──┐   packages/rag
     operator trip data  ├──► database ◄───────┘   retrieval pipeline
     data/seed ──────────┘
```

The API owns the initial data model and migration. The scraper, rating, and RAG package
directories are reserved for the next implementation steps; the starter web page is only a
project landing page.

## Local setup

Requirements: Docker Compose v2.

```sh
docker compose up --build
```

The first API startup applies the Alembic migration. Visit:

- Web app: <http://localhost:3000>
- API health check: <http://localhost:8000/health>
- Interactive API docs: <http://localhost:8000/docs>

Load the CSV seed files after the database is ready:

```sh
docker compose exec api python -m app.seed
```

The CSV templates live in `data/seed/`. `spots.csv` accepts semicolon-separated month numbers
from 1–12; the IKO school CSV marks a spot as having a school when its `spot_name` and `country`
match a row in `spots.csv`. Seed operations update existing operators by name and spots by
name/country, so rerunning the command is safe.

The Compose database uses local-only credentials declared in `docker-compose.yml`. Change them
before exposing the database outside a development machine.

### Running checks locally

```sh
cd apps/api
pip install -e '.[dev]'
ruff check app tests migrations
mypy app tests
pytest

cd ../web
npm ci
npm run lint
npm run typecheck
npm test
```

GitHub Actions runs the same lint, type-check, and test commands for both apps on pushes and pull
requests.

## Initial data model

The initial Alembic revision creates operators, trips, spots, monthly wind statistics, and reviews.
Spot coordinates are stored as an SRID 4326 PostGIS point; `best_months` and trip `includes` are
structured database values. The migration enables PostGIS and pgvector for the planned
geospatial-search and retrieval features.

## Next steps

1. Implement Pydantic schemas and API routers for trips, operators, spots, reviews, and search.
2. Add operator scraper adapters with robots.txt checks, rate limits, cached fixtures, validation,
   and safe database upserts.
3. Implement Open-Meteo aggregation and configurable, level-specific monthly spot ratings.
4. Build the search and spot pages, including filters, operator-origin labels, map, wind chart,
   reviews, and trip cards.
5. Add pgvector ingestion and a provider-independent, cited `/search/ask` RAG endpoint.
6. Populate the seed templates with reviewed spot, IKO school, and operator data.
