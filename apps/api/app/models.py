import enum
from datetime import date, datetime
from decimal import Decimal

from geoalchemy2 import Geometry
from geoalchemy2.elements import WKBElement, WKTElement
from sqlalchemy import (
    JSON,
    CheckConstraint,
    Date,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class TripLevel(str, enum.Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"


class WaterType(str, enum.Enum):
    flat = "flat"
    chop = "chop"
    waves = "waves"


class Operator(Base):
    __tablename__ = "operators"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    country_of_origin: Mapped[str] = mapped_column(String(2))
    website: Mapped[str | None] = mapped_column(String(2048))

    trips: Mapped[list["Trip"]] = relationship(back_populates="operator")


class Spot(Base):
    __tablename__ = "spots"
    __table_args__ = (
        UniqueConstraint("name", "country", name="uq_spots_name_country"),
        CheckConstraint("coast_bearing_degrees IS NULL OR coast_bearing_degrees BETWEEN 0 AND 360"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), index=True)
    country: Mapped[str] = mapped_column(String(100))
    region: Mapped[str | None] = mapped_column(String(200))
    location: Mapped[WKBElement | WKTElement] = mapped_column(
        Geometry("POINT", srid=4326, spatial_index=True)
    )
    has_iko_school: Mapped[bool] = mapped_column(default=False)
    best_months: Mapped[list[int]] = mapped_column(ARRAY(Integer), default=list)
    water_type: Mapped[WaterType | None] = mapped_column(
        Enum(WaterType, name="water_type", values_callable=lambda items: [item.value for item in items])
    )
    notes: Mapped[str | None] = mapped_column(Text)
    coast_bearing_degrees: Mapped[float | None] = mapped_column(Float)

    trips: Mapped[list["Trip"]] = relationship(back_populates="spot")
    wind_stats: Mapped[list["WindStat"]] = relationship(back_populates="spot")
    reviews: Mapped[list["Review"]] = relationship(back_populates="spot")


class Trip(Base):
    __tablename__ = "trips"
    __table_args__ = (CheckConstraint("end_date >= start_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("operators.id", ondelete="CASCADE"))
    spot_id: Mapped[int] = mapped_column(ForeignKey("spots.id", ondelete="CASCADE"))
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    currency: Mapped[str] = mapped_column(String(3))
    level: Mapped[TripLevel] = mapped_column(
        Enum(TripLevel, name="trip_level", values_callable=lambda items: [item.value for item in items])
    )
    includes: Mapped[list[str]] = mapped_column(JSON, default=list)
    source_url: Mapped[str] = mapped_column(String(2048))
    scraped_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    operator: Mapped[Operator] = relationship(back_populates="trips")
    spot: Mapped[Spot] = relationship(back_populates="trips")


class WindStat(Base):
    __tablename__ = "wind_stats"
    __table_args__ = (UniqueConstraint("spot_id", "month", name="uq_wind_stats_spot_month"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    spot_id: Mapped[int] = mapped_column(ForeignKey("spots.id", ondelete="CASCADE"), index=True)
    month: Mapped[int] = mapped_column(Integer)
    avg_wind_knots: Mapped[float | None] = mapped_column(Float)
    pct_days_kiteable: Mapped[float | None] = mapped_column(Float)
    dominant_direction: Mapped[str | None] = mapped_column(String(16))
    avg_temp_air: Mapped[float | None] = mapped_column(Float)
    avg_temp_water: Mapped[float | None] = mapped_column(Float)

    spot: Mapped[Spot] = relationship(back_populates="wind_stats")


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (CheckConstraint("rating BETWEEN 1 AND 5"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    spot_id: Mapped[int] = mapped_column(ForeignKey("spots.id", ondelete="CASCADE"), index=True)
    user: Mapped[str | None] = mapped_column(String(200))
    rating: Mapped[int] = mapped_column(Integer)
    text: Mapped[str] = mapped_column(Text)
    visited_month: Mapped[int | None] = mapped_column(Integer)
    level: Mapped[TripLevel | None] = mapped_column(
        Enum(TripLevel, name="trip_level", values_callable=lambda items: [item.value for item in items])
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    spot: Mapped[Spot] = relationship(back_populates="reviews")
