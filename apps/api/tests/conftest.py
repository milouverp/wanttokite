"""Testopzet: een echte PostgreSQL-database (met PostGIS + pgvector).

Zet TEST_DATABASE_URL, of gebruik de standaard die bij docker compose hoort.
Elke test draait in een transactie die na afloop wordt teruggedraaid.
"""

import os
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path

import pytest

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL", "postgresql+psycopg://kite:kite@localhost:5432/wanttokite_test"
)
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from geoalchemy2 import WKTElement  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.db import get_session  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Level, Operator, Spot, Trip, WaterType  # noqa: E402

API_DIR = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def engine():  # type: ignore[no-untyped-def]
    cfg = Config(str(API_DIR / "alembic.ini"))
    command.upgrade(cfg, "head")
    eng = create_engine(TEST_DATABASE_URL)
    yield eng
    eng.dispose()


@pytest.fixture
def session(engine) -> Iterator[Session]:  # type: ignore[no-untyped-def]
    with engine.connect() as conn:
        trans = conn.begin()
        sess = Session(bind=conn, join_transaction_mode="create_savepoint")
        yield sess
        sess.close()
        trans.rollback()


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_session] = lambda: session
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def sample_data(session: Session) -> dict[str, object]:
    """Een paar spots, organisaties en reizen om tegen te testen."""
    tarifa = Spot(
        slug="ES-TARIFA",
        name="Tarifa",
        country="Spanje",
        country_code="ES",
        location=WKTElement("POINT(-5.62 36.03)", srid=4326),
        has_iko_school=True,
        best_months=[4, 5, 6, 7, 8, 9, 10],
        water_types=[WaterType.chop, WaterType.waves],
        levels=[Level.all],
    )
    dakhla = Spot(
        slug="MA-DAKHLA",
        name="Dakhla",
        country="Marokko",
        country_code="MA",
        location=WKTElement("POINT(-15.93 23.80)", srid=4326),
        has_iko_school=True,
        best_months=[3, 4, 5, 6, 7, 8, 9, 10],
        water_types=[WaterType.flat],
        levels=[Level.beginner],
    )
    zanzibar = Spot(
        slug="TZ-ZANZIBAR",
        name="Zanzibar (Paje)",
        country="Tanzania",
        country_code="TZ",
        location=WKTElement("POINT(39.54 -6.27)", srid=4326),
        best_months=[1, 2, 6, 7, 8, 9, 12],
        water_types=[WaterType.flat, WaterType.shallow],
        levels=[Level.beginner, Level.intermediate],
    )
    kiteactive = Operator(slug="kiteactive", name="KiteActive", country_of_origin="NL")
    sportif = Operator(slug="sportif-travel", name="Sportif Travel", country_of_origin="GB")
    session.add_all(
        [
            tarifa,
            dakhla,
            zanzibar,
            kiteactive,
            sportif,
            Trip(
                operator=kiteactive,
                spot=tarifa,
                title="Tarifa Spring Break",
                price=Decimal("699"),
                level=Level.all,
                source_url="https://example.com/tarifa",
            ),
            Trip(
                operator=sportif,
                spot=dakhla,
                title="Dakhla Kite Week",
                price=Decimal("1795"),
                currency="GBP",
                level=Level.beginner,
                source_url="https://example.com/dakhla",
            ),
        ]
    )
    session.flush()
    return {"tarifa": tarifa, "dakhla": dakhla, "kiteactive": kiteactive}
