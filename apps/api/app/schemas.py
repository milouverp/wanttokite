"""Pydantic-schema's voor de API-responses en -requests."""

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models import Level, WaterType


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class OperatorOut(ORMModel):
    id: int
    slug: str
    name: str
    country_of_origin: str | None
    website: str | None
    kind: str | None
    destinations: str | None
    price_from: Decimal | None
    currency: str | None
    data_quality: str | None


class SchoolOut(ORMModel):
    id: int
    name: str
    iko_url: str | None


class WindStatOut(ORMModel):
    month: int
    avg_wind_knots: float | None
    avg_gust_knots: float | None
    kiteable_days_ratio: float | None
    dominant_direction_deg: int | None
    air_temp_c: float | None
    water_temp_c: float | None
    source: str | None


class SpotOut(ORMModel):
    id: int
    slug: str
    name: str
    country: str
    country_code: str
    region: str | None
    lat: float
    lon: float
    has_iko_school: bool
    best_months: list[int]
    wind_description: str | None
    water_types: list[WaterType]
    levels: list[Level]


class SpotDetail(SpotOut):
    notes: str | None
    conditions_source: str | None
    schools: list[SchoolOut]
    wind_stats: list[WindStatOut]
    review_count: int
    avg_rating: float | None


class TripOut(ORMModel):
    id: int
    title: str
    operator: OperatorOut
    spot_slug: str | None
    start_date: date | None
    end_date: date | None
    duration_days: int | None
    price: Decimal | None
    currency: str
    level: Level | None
    includes: list[str]
    source_url: str
    scraped_at: datetime | None


class ReviewIn(BaseModel):
    spot_slug: str
    author_name: str = Field(min_length=1, max_length=100)
    rating: int = Field(ge=1, le=5)
    level: Level | None = None
    month_visited: int | None = Field(default=None, ge=1, le=12)
    title: str | None = Field(default=None, max_length=200)
    body: str = Field(min_length=10, max_length=5000)


class ReviewOut(ORMModel):
    id: int
    author_name: str
    rating: int
    level: Level | None
    month_visited: int | None
    title: str | None
    body: str
    created_at: datetime


class SpotSearchResult(BaseModel):
    spot: SpotOut
    trip_count: int
    cheapest_trip_price: Decimal | None
