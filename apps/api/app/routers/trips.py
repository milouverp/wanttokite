from datetime import date
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.db import get_session
from app.models import Level, Operator, Spot, Trip
from app.schemas import OperatorOut, TripOut

router = APIRouter(prefix="/trips", tags=["trips"])

SessionDep = Annotated[Session, Depends(get_session)]


def to_out(trip: Trip) -> TripOut:
    return TripOut(
        id=trip.id,
        title=trip.title,
        operator=OperatorOut.model_validate(trip.operator),
        spot_slug=trip.spot.slug if trip.spot else None,
        start_date=trip.start_date,
        end_date=trip.end_date,
        duration_days=trip.duration_days,
        price=trip.price,
        currency=trip.currency,
        level=trip.level,
        includes=trip.includes,
        source_url=trip.source_url,
        scraped_at=trip.scraped_at,
    )


@router.get("", response_model=list[TripOut])
def list_trips(
    session: SessionDep,
    spot: Annotated[str | None, Query(description="Spot-slug, bv. ES-TARIFA")] = None,
    operator_country: Annotated[str | None, Query(description="Land van herkomst, ISO2")] = None,
    max_price: Decimal | None = None,
    level: Level | None = None,
    start_after: date | None = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> list[TripOut]:
    stmt = (
        select(Trip)
        .join(Trip.operator)
        .outerjoin(Trip.spot)
        .options(joinedload(Trip.operator), joinedload(Trip.spot))
        .order_by(Trip.start_date.nulls_last(), Trip.price.nulls_last())
        .limit(limit)
    )
    if spot:
        stmt = stmt.where(Spot.slug == spot)
    if operator_country:
        stmt = stmt.where(Operator.country_of_origin == operator_country.upper())
    if max_price is not None:
        stmt = stmt.where(Trip.price <= max_price)
    if level:
        stmt = stmt.where(Trip.level.in_([level, Level.all]))
    if start_after:
        stmt = stmt.where(Trip.start_date >= start_after)
    return [to_out(t) for t in session.scalars(stmt)]
