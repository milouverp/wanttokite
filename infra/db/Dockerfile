# PostgreSQL 16 + pgvector + PostGIS 3 in één image.
# Basis is de officiële pgvector-image (actuele Debian met de PGDG-repository al ingesteld);
# PostGIS komt erbij via apt.
FROM pgvector/pgvector:pg16

RUN apt-get update \
    && apt-get install -y --no-install-recommends postgresql-16-postgis-3 \
    && rm -rf /var/lib/apt/lists/*

COPY init.sql /docker-entrypoint-initdb.d/20-extensions.sql
