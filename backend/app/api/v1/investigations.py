from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.investigation import Investigation, InvestigationCreate, InvestigationUpdate
from app.services.investigations import InvestigationService


router = APIRouter()


@router.get(
    "",
    response_model=list[Investigation],
    summary="List investigations",
    description="Return the solo-analyst investigation workspace with targets, hypotheses, notes, and current status.",
)
def list_investigations(db: Session = Depends(get_db)) -> list[Investigation]:
    return InvestigationService(db).list_investigations()


@router.post(
    "",
    response_model=Investigation,
    summary="Create an investigation",
    description="Create a new investigation workspace for a target, hypothesis, or artifact cluster.",
)
def create_investigation(
    payload: InvestigationCreate, db: Session = Depends(get_db)
) -> Investigation:
    return InvestigationService(db).create_investigation(payload)


@router.patch(
    "/{investigation_id}",
    response_model=Investigation,
    summary="Update an investigation",
    description="Update notes, hypothesis, or lifecycle state for an existing investigation.",
)
def update_investigation(
    investigation_id: str, payload: InvestigationUpdate, db: Session = Depends(get_db)
) -> Investigation:
    return InvestigationService(db).update_investigation(investigation_id, payload)


@router.post(
    "/{investigation_id}/link-finding/{finding_id}",
    response_model=Investigation,
    summary="Link a finding to an investigation",
    description="Append a finding ID to an investigation workspace so analysts can attach queue items directly to a case.",
)
def link_finding_to_investigation(
    investigation_id: str, finding_id: str, db: Session = Depends(get_db)
) -> Investigation:
    return InvestigationService(db).link_finding(investigation_id, finding_id)
