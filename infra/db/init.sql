-- Draait één keer, bij het aanmaken van een verse database-volume.
-- Alembic maakt de extensies ook aan; zo werken ze meteen.
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS vector;

-- Aparte database voor de tests, zodat die je echte data niet raken.
CREATE DATABASE wanttokite_test;
\connect wanttokite_test
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS vector;
