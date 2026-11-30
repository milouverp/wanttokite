"""Eerste versie van zoeken: spots op maand en niveau, met reisaanbod binnen budget.

De volledige zoekfunctie (en later de RAG-chat) bouwt hierop voort.
"""

from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select, true
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Level, Operator, Spot, Trip
from app.schemas import SpotOut, SpotSearchResult

router = APIRouter(prefix="/search", tags=["search"])

SessionDep = Annotated[Session, Depends(get_session)]


@router.get("", response_model=list[SpotSearchResult])
def search(
    session: SessionDep,
    month: Annotated[int | None, Query(ge=1, le=12)] = None,
    level: Level | None = None,
    max_price: Decimal | None = None,
    operator_country: Annotated[str | None, Query(description="ISO2, bv. NL")] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
) -> list[SpotSearchResult]:
    trip_filter = [Trip.spot_id == Spot.id]
    if max_price is not None:
        trip_filter.append(Trip.price <= max_price)
    if operator_country:
        trip_filter.append(
            Trip.operator_id.in_(
                select(Operator.id).where(Operator.country_of_origin == operator_country.upper())
            )
        )

    trips = (
        select(func.count(Trip.id), func.min(Trip.price))
        .where(*trip_filter)
        .correlate(Spot)
        .lateral("trips_agg")
    )
    stmt = (
        select(Spot, trips.c[0].label("trip_count"), trips.c[1].label("cheapest"))
        .join(trips, true())
        .order_by(trips.c[0].desc(), Spot.name)
        .limit(limit)
    )
    if month:
        stmt = stmt.where(Spot.best_months.contains([month]))
    if level:
        stmt = stmt.where(Spot.levels.overlap([level, Level.all]))
    if max_price is not None or operator_country:
        stmt = stmt.where(trips.c[0] > 0)

    return [
        SpotSearchResult(
            spot=SpotOut.model_validate(spot), trip_count=count, cheapest_trip_price=cheapest
        )
        for spot, count, cheapest in session.execute(stmt)
    ]
