# Uitleg: hoe wanttokite in elkaar zit

Deze uitleg is voor als je nieuw bent met (een deel van) deze tools. Je hoeft niet alles in één keer te snappen. Lees het eerste stuk, start het project, en kom terug als je ergens aan gaat werken.

## Het grote plaatje

Een website als deze bestaat uit drie lagen die met elkaar praten:

1. **De frontend** (`apps/web`) is wat je in de browser ziet. Gebouwd met **Next.js**, een framework bovenop React. Tailwind regelt de opmaak met classes als `text-sm` en `rounded-lg`.
2. **De API** (`apps/api`) is de backend. Die krijgt vragen als "geef alle spots in maart voor beginners" en antwoordt met JSON. Gebouwd met **FastAPI** (Python).
3. **De database** bewaart alle data. We gebruiken **PostgreSQL** met twee uitbreidingen:
   - **PostGIS** voor locaties (coördinaten van spots, afstanden berekenen);
   - **pgvector** voor embeddings, nodig voor de AI-zoekfunctie (RAG) in stap 7.

De browser praat met Next.js, Next.js praat met de API, de API praat met de database.

## Wat is Docker en waarom gebruiken we het?

Zonder Docker moet je PostgreSQL, PostGIS, pgvector, Python en Node.js allemaal zelf installeren, in de juiste versies. Docker stopt elk onderdeel in een eigen **container**: een soort mini-computer met precies de software die nodig is.

`docker-compose.yml` beschrijft drie containers:

| Container | Wat | Adres |
| --- | --- | --- |
| `db` | PostgreSQL + PostGIS + pgvector | `localhost:5432` |
| `api` | FastAPI | http://localhost:8000/docs |
| `web` | Next.js | http://localhost:3000 |

## Het project starten

1. Installeer [Docker Desktop](https://www.docker.com/products/docker-desktop/) en start het.
2. Haal de code op (eenmalig):
   ```bash
   git clone https://github.com/milouverp/wanttokite.git
   cd wanttokite
   ```
3. Start alles:
   ```bash
   docker compose up --build
   ```
   De eerste keer duurt dit een paar minuten. Je ziet logs van alle drie de containers voorbijkomen.
4. Open http://localhost:3000. Je ziet de homepage. Op "Spots" staat nog "Nog geen spots in de database": klopt, dat is stap 2!
5. Open http://localhost:8000/docs. Dit is de automatische documentatie van de API. Klik op een endpoint, dan "Try it out" en "Execute" om het uit te proberen.

Stoppen: `Ctrl+C`, of `docker compose down`. De data blijft bewaard in een Docker-volume. Wil je een helemaal lege database? `docker compose down -v`.

## Een rondleiding door de code

### De API (`apps/api`)

| Bestand | Wat staat erin |
| --- | --- |
| `app/models.py` | **Het datamodel.** Elke class is een tabel: `Spot`, `Operator`, `Trip`, `School`, `WindStat`, `Review`. Begin hier. |
| `app/schemas.py` | Hoe de JSON eruitziet die de API teruggeeft en accepteert (Pydantic). |
| `app/routers/` | De endpoints, per onderwerp. `spots.py` bevat bijvoorbeeld `GET /spots` en `GET /spots/{slug}`. |
| `app/db.py` | Verbinding met de database. |
| `app/main.py` | Zet de app in elkaar en koppelt alle routers. |
| `alembic/versions/` | **Migraties**: de stappen die de tabellen in de database aanmaken of veranderen. |
| `tests/` | Automatische tests. |

**Migraties, wat is dat?** Als je in `models.py` een kolom toevoegt, weet de database dat nog niet. Met Alembic maak je een migratie die de database bijwerkt:

```bash
cd apps/api
uv run alembic revision --autogenerate -m "voeg kolom X toe"   # maakt een nieuw bestand in alembic/versions
uv run alembic upgrade head                                     # voert het uit
```

Controleer het gegenereerde bestand altijd even voordat je het uitvoert.

### De frontend (`apps/web`)

| Bestand | Wat staat erin |
| --- | --- |
| `src/app/page.tsx` | De homepage. |
| `src/app/spots/page.tsx` | De spots-pagina (`/spots`). In Next.js is elke map in `src/app` een URL. |
| `src/app/layout.tsx` | De header en footer om elke pagina heen. |
| `src/lib/api.ts` | Functies om data uit de API op te halen. |

### De rest

- `data/seed/` bevat de CSV's die we eerder hebben verzameld.
- `packages/` krijgt later de scrapers, de spot-rating en de RAG-code.
- `.github/workflows/ci.yml` laat GitHub bij elke pull request automatisch de tests en checks draaien. Een groen vinkje betekent dat alles slaagt.

## Zelf ontwikkelen zonder Docker (sneller voor dagelijks werk)

Als je aan de code werkt, wil je dat wijzigingen meteen zichtbaar zijn. Draai dan alleen de database in Docker en de rest direct:

```bash
docker compose up -d db

# Terminal 1: de API
cd apps/api
uv sync                       # installeert Python-packages (uv: https://docs.astral.sh/uv/)
uv run alembic upgrade head
uv run uvicorn app.main:app --reload

# Terminal 2: de frontend
cd apps/web
npm install
npm run dev
```

`--reload` en `npm run dev` herladen automatisch als je een bestand opslaat.

## Stap 2: data inladen (jouw oefening)

Het bestand `apps/api/app/seed.py` staat klaar met een skelet en `TODO`'s. Het doel: de drie CSV's uit `data/seed/` in de database zetten. Zo pak je het aan:

1. **Lees eerst de data.** Open `data/seed/spots.csv` en kijk welke kolommen er zijn. Vergelijk ze met de `Spot`-class in `app/models.py`. Welke kolom hoort bij welk veld?
2. **Begin met organisaties.** `load_operators` is de makkelijkste: per rij een `Operator(...)` maken en `session.add(...)` doen. Draai het script en kijk in http://localhost:8000/docs bij `GET /operators` of ze erin staan.
3. **Dan de spots.** Hier zitten een paar vertalingen in, die staan als hint bovenaan `seed.py`. Een tip: schrijf kleine hulpfuncties, zoals `parse_months("4,5,6") -> [4, 5, 6]`.
4. **Dan de scholen.** Die koppel je aan een spot via `spot_id` uit de CSV. Zoek de spot op met `select(Spot).where(Spot.slug == ...)`.
5. **Maak het herhaalbaar.** Als je het script twee keer draait, mag er niets dubbel in komen. Kijk of een rij met dezelfde `slug` al bestaat, en sla hem dan over of werk hem bij.
6. **Schrijf een test.** In `tests/` staan voorbeelden. Een test voor `parse_months` is een mooie eerste.

Script draaien:

```bash
cd apps/api
uv run python -m app.seed
```

Vastgelopen? Vraag het gerust, dan kijken we er samen naar.

## Woordenlijst

- **Endpoint**: een URL van de API, zoals `GET /spots`.
- **ORM** (SQLAlchemy): schrijf Python in plaats van SQL. `select(Spot).where(...)` wordt een SQL-query.
- **Migratie**: een versie van het databaseschema, zodat iedereen dezelfde tabellen heeft.
- **Container**: een afgeschermde omgeving met precies de software die één onderdeel nodig heeft.
- **CI** (Continuous Integration): automatische checks bij elke wijziging op GitHub.
- **Embedding**: een tekst omgezet in een lijst getallen, zodat je kunt zoeken op betekenis. Nodig voor RAG.
- **RAG** (Retrieval-Augmented Generation): een AI-model laten antwoorden op basis van jouw eigen data, door eerst relevante stukken op te zoeken.
