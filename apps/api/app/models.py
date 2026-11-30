"""Datamodel van wanttokite.

Een reisorganisatie (Operator) biedt reizen (Trip) aan naar een kitespot (Spot).
Per spot bewaren we windstatistieken per maand (WindStat), de IKO-scholen die er
zitten (School) en de meningen van kiters (Review).
"""

from __future__ import annotations

import enum
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from geoalchemy2 import Geography, Geometry
from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    cast,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, column_property, mapped_column, relationship

from app.db import Base

# Dimensie van de embeddings voor de RAG-stap. Pas aan als je een ander model kiest.
EMBEDDING_DIM = 1024


class Level(enum.StrEnum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"
    expert = "expert"
    all = "all"


class WaterType(enum.StrEnum):
    flat = "flat"
    shallow = "shallow"
    chop = "chop"
    waves = "waves"
    reef = "reef"
    current = "current"


class Operator(Base):
    """Een reisorganisatie die kitereizen aanbiedt."""

    __tablename__ = "operators"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200))
    # ISO 3166-1 alpha-2, bv. "NL" voor KiteActive. Leeg als het land onbekend is.
    country_of_origin: Mapped[str | None] = mapped_column(String(2), index=True)
    website: Mapped[str | None] = mapped_column(String(500))
    kind: Mapped[str | None] = mapped_column(String(200))
    destinations: Mapped[str | None] = mapped_column(Text)
    price_from: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    currency: Mapped[str | None] = mapped_column(String(3))
    data_quality: Mapped[str | None] = mapped_column(String(20))
    notes: Mapped[str | None] = mapped_column(Text)
    source_url: Mapped[str | None] = mapped_column(String(500))
    checked_on: Mapped[date | None] = mapped_column(Date)

    trips: Mapped[list[Trip]] = relationship(back_populates="operator")


class Spot(Base):
    """Een kitespot (stad of omgeving)."""

    __tablename__ = "spots"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Stabiele sleutel uit de seed-data, bv. "ES-TARIFA".
    slug: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200))
    country: Mapped[str] = mapped_column(String(100))
    country_code: Mapped[str] = mapped_column(String(2), index=True)
    region: Mapped[str | None] = mapped_column(String(200))
    location: Mapped[Any] = mapped_column(
        Geography(geometry_type="POINT", srid=4326, spatial_index=True)
    )
    lat: Mapped[float] = column_property(func.ST_Y(cast(location, Geometry)))
    lon: Mapped[float] = column_property(func.ST_X(cast(location, Geometry)))
    has_iko_school: Mapped[bool] = mapped_column(default=False)
    best_months: Mapped[list[int]] = mapped_column(ARRAY(SmallInteger), default=list)
    wind_description: Mapped[str | None] = mapped_column(String(300))
    water_types: Mapped[list[WaterType]] = mapped_column(
        ARRAY(Enum(WaterType, name="water_type")), default=list
    )
    levels: Mapped[list[Level]] = mapped_column(ARRAY(Enum(Level, name="level")), default=list)
    notes: Mapped[str | None] = mapped_column(Text)
    # Herkomst van de condities: "assumption" totdat ze met windstatistieken zijn gecheckt.
    conditions_source: Mapped[str | None] = mapped_column(String(300))

    schools: Mapped[list[School]] = relationship(back_populates="spot")
    trips: Mapped[list[Trip]] = relationship(back_populates="spot")
    wind_stats: Mapped[list[WindStat]] = relationship(
        back_populates="spot", order_by="WindStat.month"
    )
    reviews: Mapped[list[Review]] = relationship(back_populates="spot")


class School(Base):
    """Een IKO-gecertificeerde kiteschool bij een spot."""

    __tablename__ = "schools"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    spot_id: Mapped[int] = mapped_column(ForeignKey("spots.id", ondelete="CASCADE"), index=True)
    iko_url: Mapped[str | None] = mapped_column(String(500))
    notes: Mapped[str | None] = mapped_column(Text)

    spot: Mapped[Spot] = relationship(back_populates="schools")


class Trip(Base):
    """Een concrete reis van een organisatie, later gevuld door de scrapers."""

    __tablename__ = "trips"
    __table_args__ = (
        CheckConstraint("end_date IS NULL OR start_date IS NULL OR end_date >= start_date"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    operator_id: Mapped[int] = mapped_column(
        ForeignKey("operators.id", ondelete="CASCADE"), index=True
    )
    spot_id: Mapped[int | None] = mapped_column(
        ForeignKey("spots.id", ondelete="SET NULL"), index=True
    )
    title: Mapped[str] = mapped_column(String(300))
    start_date: Mapped[date | None] = mapped_column(Date, index=True)
    end_date: Mapped[date | None] = mapped_column(Date)
    duration_days: Mapped[int | None] = mapped_column(Integer)
    price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), index=True)
    currency: Mapped[str] = mapped_column(String(3), default="EUR")
    level: Mapped[Level | None] = mapped_column(Enum(Level, name="level"))
    includes: Mapped[list[str]] = mapped_column(ARRAY(String(100)), default=list)
    source_url: Mapped[str] = mapped_column(String(500))
    scraped_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    operator: Mapped[Operator] = relationship(back_populates="trips")
    spot: Mapped[Spot | None] = relationship(back_populates="trips")


class WindStat(Base):
    """Windklimaat van een spot in één maand (bv. uit Open-Meteo historische data)."""

    __tablename__ = "wind_stats"
    __table_args__ = (
        UniqueConstraint("spot_id", "month"),
        CheckConstraint("month BETWEEN 1 AND 12"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    spot_id: Mapped[int] = mapped_column(ForeignKey("spots.id", ondelete="CASCADE"))
    month: Mapped[int] = mapped_column(SmallInteger)
    avg_wind_knots: Mapped[float | None]
    avg_gust_knots: Mapped[float | None]
    # Aandeel dagen met kitebare wind (bv. 12-35 knopen), 0..1.
    kiteable_days_ratio: Mapped[float | None]
    dominant_direction_deg: Mapped[int | None] = mapped_column(SmallInteger)
    air_temp_c: Mapped[float | None]
    water_temp_c: Mapped[float | None]
    source: Mapped[str | None] = mapped_column(String(100))
    period: Mapped[str | None] = mapped_column(String(20))

    spot: Mapped[Spot] = relationship(back_populates="wind_stats")


class Review(Base):
    """Een mening van een kiter over een spot."""

    __tablename__ = "reviews"
    __table_args__ = (
        CheckConstraint("rating BETWEEN 1 AND 5"),
        CheckConstraint("month_visited IS NULL OR month_visited BETWEEN 1 AND 12"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    spot_id: Mapped[int] = mapped_column(ForeignKey("spots.id", ondelete="CASCADE"), index=True)
    author_name: Mapped[str] = mapped_column(String(100))
    rating: Mapped[int] = mapped_column(SmallInteger)
    level: Mapped[Level | None] = mapped_column(Enum(Level, name="level"))
    month_visited: Mapped[int | None] = mapped_column(SmallInteger)
    title: Mapped[str | None] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text)
    # Gevuld in de RAG-stap; leeg tot die tijd.
    embedding: Mapped[list[float] | None] = mapped_column(Vector(EMBEDDING_DIM))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    spot: Mapped[Spot] = relationship(back_populates="reviews")
