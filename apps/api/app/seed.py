"""Seed-data inladen: van data/seed/*.csv naar de database.

>>> Dit is een oefening voor stap 2. <<<
Uitleg en hints staan in docs/uitleg.md (sectie "Stap 2: data inladen").

Draaien (vanuit apps/api):

    uv run python -m app.seed

Het idee, in drie functies:

1. load_operators(): lees kitereisorganisaties.csv en maak per rij een Operator.
   Let op: land_herkomst is niet altijd een nette landcode ("UK", "onbekend", ...).
2. load_spots(): lees spots.csv en maak per rij een Spot.
   - location maak je met WKTElement(f"POINT({lon} {lat})", srid=4326)  (eerst lon!)
   - beste_maanden "4,5,6" -> [4, 5, 6]
   - waterType "vlak;chop" -> [WaterType.flat, WaterType.chop]
   - niveau "beginner;gevorderd" -> [Level.beginner, Level.intermediate]
3. load_schools(): lees iko_scholen.csv en koppel elke school via spot_id aan een Spot.

Maak het script "idempotent": twee keer draaien mag geen dubbele rijen opleveren.
"""

import csv
from pathlib import Path

from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import SessionLocal


def read_csv(path: Path) -> list[dict[str, str]]:
    # utf-8-sig haalt het onzichtbare BOM-teken aan het begin van de Excel-CSV's weg.
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_operators(session: Session, seed_dir: Path) -> int:
    rows = read_csv(seed_dir / "kitereisorganisaties.csv")
    # TODO (stap 2): maak van elke rij een Operator en voeg die toe aan de session.
    raise NotImplementedError(f"Nog te bouwen: {len(rows)} organisaties inladen")


def load_spots(session: Session, seed_dir: Path) -> int:
    rows = read_csv(seed_dir / "spots.csv")
    # TODO (stap 2)
    raise NotImplementedError(f"Nog te bouwen: {len(rows)} spots inladen")


def load_schools(session: Session, seed_dir: Path) -> int:
    rows = read_csv(seed_dir / "iko_scholen.csv")
    # TODO (stap 2)
    raise NotImplementedError(f"Nog te bouwen: {len(rows)} scholen inladen")


def main() -> None:
    seed_dir = get_settings().seed_dir
    with SessionLocal() as session:
        print("operators:", load_operators(session, seed_dir))
        print("spots:", load_spots(session, seed_dir))
        print("schools:", load_schools(session, seed_dir))
        session.commit()


if __name__ == "__main__":
    main()
