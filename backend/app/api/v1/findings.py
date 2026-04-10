from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.finding import Finding, FindingDetail, FindingUpdate
from app.services.findings import FindingsService


router = APIRouter()


@router.get(
    "",
    response_model=list[Finding],
    summary="List findings",
    description="Return the analyst queue of findings ordered by first seen time.",
)
def list_findings(db: Session = Depends(get_db)) -> list[Finding]:
    return FindingsService(db).list_findings()


@router.get(
    "/summary",
    summary="Summarize finding volume",
    description="Return aggregate counts for severity, active findings, and suppressed findings.",
)
def findings_summary(db: Session = Depends(get_db)) -> dict[str, int]:
    return FindingsService(db).summary()


@router.get(
    "/{finding_id}",
    response_model=FindingDetail,
    summary="Get finding detail",
    description="Return a single finding with extracted observables and repeated-artifact correlations.",
)
def get_finding(finding_id: str, db: Session = Depends(get_db)) -> FindingDetail:
    return FindingsService(db).get_finding(finding_id)


@router.patch(
    "/{finding_id}",
    response_model=FindingDetail,
    summary="Update finding workflow state",
    description="Update status and analyst notes for triage, investigation, suppression, or resolution.",
)
def update_finding(
    finding_id: str, payload: FindingUpdate, db: Session = Depends(get_db)
) -> FindingDetail:
    return FindingsService(db).update_finding(finding_id, payload)
