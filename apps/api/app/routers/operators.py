from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Operator
from app.schemas import OperatorOut

router = APIRouter(prefix="/operators", tags=["operators"])

SessionDep = Annotated[Session, Depends(get_session)]


@router.get("", response_model=list[OperatorOut])
def list_operators(
    session: SessionDep,
    country: Annotated[str | None, Query(description="Land van herkomst, ISO2 (bv. NL)")] = None,
) -> list[Operator]:
    stmt = select(Operator).order_by(Operator.name)
    if country:
        stmt = stmt.where(Operator.country_of_origin == country.upper())
    return list(session.scalars(stmt))


@router.get("/{slug}", response_model=OperatorOut)
def get_operator(slug: str, session: SessionDep) -> Operator:
    operator = session.scalar(select(Operator).where(Operator.slug == slug))
    if operator is None:
        raise HTTPException(status_code=404, detail="Organisatie niet gevonden")
    return operator
