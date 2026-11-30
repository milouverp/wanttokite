from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Review, Spot
from app.schemas import ReviewIn, ReviewOut

router = APIRouter(tags=["reviews"])

SessionDep = Annotated[Session, Depends(get_session)]


def get_spot_or_404(session: Session, slug: str) -> Spot:
    spot = session.scalar(select(Spot).where(Spot.slug == slug))
    if spot is None:
        raise HTTPException(status_code=404, detail="Spot niet gevonden")
    return spot


@router.get("/spots/{slug}/reviews", response_model=list[ReviewOut])
def list_reviews(slug: str, session: SessionDep) -> list[Review]:
    spot = get_spot_or_404(session, slug)
    stmt = select(Review).where(Review.spot_id == spot.id).order_by(Review.created_at.desc())
    return list(session.scalars(stmt))


@router.post("/reviews", response_model=ReviewOut, status_code=status.HTTP_201_CREATED)
def create_review(payload: ReviewIn, session: SessionDep) -> Review:
    # Accounts komen in een latere stap; tot die tijd is author_name vrije tekst.
    spot = get_spot_or_404(session, payload.spot_slug)
    review = Review(spot_id=spot.id, **payload.model_dump(exclude={"spot_slug"}))
    session.add(review)
    session.commit()
    session.refresh(review)
    return review
