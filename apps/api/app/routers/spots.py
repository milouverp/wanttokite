from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.db import get_session
from app.models import Level, Review, Spot
from app.schemas import SpotDetail, SpotOut

router = APIRouter(prefix="/spots", tags=["spots"])

SessionDep = Annotated[Session, Depends(get_session)]


@router.get("", response_model=list[SpotOut])
def list_spots(
    session: SessionDep,
    country: Annotated[str | None, Query(description="Land van de spot, ISO2 (bv. ES)")] = None,
    month: Annotated[int | None, Query(ge=1, le=12, description="Goede kitemaand")] = None,
    level: Level | None = None,
    iko_only: bool = False,
) -> list[Spot]:
    stmt = select(Spot).order_by(Spot.country, Spot.name)
    if country:
        stmt = stmt.where(Spot.country_code == country.upper())
    if month:
        stmt = stmt.where(Spot.best_months.contains([month]))
    if level:
        stmt = stmt.where(Spot.levels.overlap([level, Level.all]))
    if iko_only:
        stmt = stmt.where(Spot.has_iko_school.is_(True))
    return list(session.scalars(stmt))


@router.get("/{slug}", response_model=SpotDetail)
def get_spot(slug: str, session: SessionDep) -> SpotDetail:
    spot = session.scalar(
        select(Spot)
        .where(Spot.slug == slug)
        .options(selectinload(Spot.schools), selectinload(Spot.wind_stats))
    )
    if spot is None:
        raise HTTPException(status_code=404, detail="Spot niet gevonden")
    count, avg = session.execute(
        select(func.count(Review.id), func.avg(Review.rating)).where(Review.spot_id == spot.id)
    ).one()
    return SpotDetail.model_validate(
        {
            **SpotOut.model_validate(spot).model_dump(),
            "notes": spot.notes,
            "conditions_source": spot.conditions_source,
            "schools": spot.schools,
            "wind_stats": spot.wind_stats,
            "review_count": count,
            "avg_rating": float(avg) if avg is not None else None,
        }
    )
