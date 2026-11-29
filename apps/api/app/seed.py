import csv
import os
from pathlib import Path
from typing import Any

from geoalchemy2 import WKTElement
from sqlalchemy import select

from app.database import SessionLocal
from app.models import Operator, Spot, WaterType


seed_directory = os.getenv("SEED_DATA_DIR")
SEED_DIRECTORY = (
    Path(seed_directory)
    if seed_directory
    else Path(__file__).resolve().parents[3] / "data" / "seed"
)


def parse_months(value: str) -> list[int]:
    months = sorted({int(month.strip()) for month in value.split(";") if month.strip()})
    if any(month < 1 or month > 12 for month in months):
        raise ValueError(f"Month must be between 1 and 12: {value}")
    return months


def parse_bool(value: str) -> bool:
    normalized = value.strip().lower()
    if normalized in {"true", "1", "yes"}:
        return True
    if normalized in {"false", "0", "no", ""}:
        return False
    raise ValueError(f"Invalid boolean value: {value}")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def upsert_operators(session: Any) -> int:
    rows = read_csv(SEED_DIRECTORY / "kitereisorganisaties.csv")
    for row in rows:
        operator = session.scalar(select(Operator).where(Operator.name == row["name"]))
        if operator is None:
            operator = Operator(name=row["name"])
            session.add(operator)
        operator.country_of_origin = row["country_of_origin"].strip().upper()
        operator.website = row["website"].strip() or None
    return len(rows)


def upsert_spots(session: Any) -> int:
    schools = read_csv(SEED_DIRECTORY / "iko_scholen.csv")
    school_spots = {
        (row["spot_name"].strip().casefold(), row["country"].strip().casefold())
        for row in schools
    }

    rows = read_csv(SEED_DIRECTORY / "spots.csv")
    for row in rows:
        name, country = row["name"].strip(), row["country"].strip()
        spot = session.scalar(
            select(Spot).where(Spot.name == name, Spot.country == country)
        )
        if spot is None:
            spot = Spot(name=name, country=country)
            session.add(spot)
        spot.region = row["region"].strip() or None
        latitude, longitude = float(row["latitude"]), float(row["longitude"])
        spot.location = WKTElement(f"POINT({longitude} {latitude})", srid=4326)
        spot.has_iko_school = parse_bool(row["has_iko_school"]) or (
            name.casefold(),
            country.casefold(),
        ) in school_spots
        spot.best_months = parse_months(row["best_months"])
        water_type = row["water_type"].strip().lower()
        spot.water_type = WaterType(water_type) if water_type else None
        spot.notes = row["notes"].strip() or None
        bearing = row["coast_bearing_degrees"].strip()
        spot.coast_bearing_degrees = float(bearing) if bearing else None
    return len(rows)


def seed() -> tuple[int, int]:
    with SessionLocal.begin() as session:
        operator_count = upsert_operators(session)
        spot_count = upsert_spots(session)
    return operator_count, spot_count


if __name__ == "__main__":
    operators, spots = seed()
    print(f"Seeded {operators} operators and {spots} spots.")
