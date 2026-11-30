# 🪁 wanttokite

**Vind je volgende kitereis.** wanttokite brengt kitereizen van organisaties uit verschillende landen samen op één plek. Zoek op maand, budget en niveau, zie hoe de wind op een spot per seizoen is, en lees wat andere kiters ervan vinden.

> Ik zocht een spontane kitereis en merkte hoe lastig dat is: elke organisatie heeft eigen niveaus, prijzen en bestemmingen, en of de wind in die week goed is moet je zelf uitzoeken. Dit project maakt dat overzicht.

## Status

Dit project wordt stap voor stap gebouwd. Na elke stap staat er iets werkends.

- [x] **1. Basis**: monorepo, datamodel, API, frontend, Docker, CI
- [ ] **2. Data inladen**: 84 spots, 128 IKO-scholen en 18 reisorganisaties in de database
- [ ] **3. Windcondities**: windstatistieken per spot per maand (Open-Meteo) en een kitescore per seizoen
- [ ] **4. Zoeken en filteren** op maand, budget, niveau en land van herkomst
- [ ] **5. Scrapers** die reizen van organisaties automatisch binnenhalen
- [ ] **6. Reviews** en accounts
- [ ] **7. RAG-chat**: "waar kan ik in maart als beginner kiten voor onder €1000?"
- [ ] **8. Live**

## Architectuur

```
┌──────────────┐   HTTP/JSON   ┌──────────────┐   SQL    ┌───────────────────────────┐
│  Next.js     │ ────────────▶ │  FastAPI     │ ───────▶ │  PostgreSQL               │
│  apps/web    │               │  apps/api    │          │  + PostGIS (locaties)     │
│  :3000       │               │  :8000       │          │  + pgvector (embeddings)  │
└──────────────┘               └──────────────┘          └───────────────────────────┘
                                      ▲
                     packages/scrapers, rating, rag (latere stappen)
```

| Map | Wat |
| --- | --- |
| `apps/web` | Next.js (App Router, TypeScript, Tailwind). Server Components halen data uit de API. |
| `apps/api` | FastAPI met SQLAlchemy 2 en Alembic-migraties. Routers: `spots`, `operators`, `trips`, `reviews`, `search`. |
| `packages/` | Scrapers, spot-rating en RAG. Nog leeg. |
| `data/seed` | CSV's met spots, IKO-scholen en reisorganisaties. |
| `infra/db` | Database-image: PostGIS + pgvector. |
| `docs/` | [Uitleg voor beginners](docs/uitleg.md). |

### Datamodel

```
Operator ──< Trip >── Spot ──< School
 (land van           │  └──< WindStat (per maand)
  herkomst)          └──< Review (met embedding voor RAG)
```

- **Operator**: reisorganisatie, met `country_of_origin` (bv. KiteActive → NL).
- **Spot**: kitespot met locatie als PostGIS-`geography`, beste maanden, watertype en niveaus.
- **Trip**: concrete reis met data, prijs, niveau en bron-URL (gevuld door scrapers).
- **WindStat**: gemiddelde wind, vlagen en aandeel kitebare dagen per spot per maand.
- **Review**: mening van een kiter, met een `vector`-kolom voor de RAG-stap.

## Lokaal draaien

Je hebt [Docker Desktop](https://www.docker.com/products/docker-desktop/) nodig.

```bash
docker compose up --build
```

- Frontend: http://localhost:3000
- API-documentatie (Swagger): http://localhost:8000/docs

### Zonder Docker ontwikkelen

```bash
docker compose up -d db                 # alleen de database

cd apps/api
uv sync                                 # https://docs.astral.sh/uv/
uv run alembic upgrade head
uv run uvicorn app.main:app --reload

cd apps/web
npm install
npm run dev
```

### Tests en checks

```bash
cd apps/api && uv run pytest && uv run ruff check . && uv run mypy app
cd apps/web && npm run lint && npm run typecheck
```

GitHub Actions draait dezelfde checks op elke pull request.

## Techkeuzes

- **PostGIS** omdat spots locaties zijn: straks zoeken op afstand ("spots binnen 200 km van Lissabon") en op de kaart tonen.
- **pgvector** zodat embeddings voor de RAG-chat in dezelfde database staan als de rest, zonder losse vector-database.
- **FastAPI + Pydantic** voor een getypeerde API met automatische documentatie op `/docs`.
- **Tests tegen een echte Postgres** in plaats van SQLite, omdat de queries PostGIS- en array-functies gebruiken.
