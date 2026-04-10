from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.finding import FindingModel
from app.models.source import SourceModel


router = APIRouter()


@router.get("/health")
def system_health(db: Session = Depends(get_db)) -> dict[str, object]:
    db.execute(text("SELECT 1"))

    findings_total = db.query(FindingModel).count()
    sources_total = db.query(SourceModel).count()
    scheduled_sources = db.query(SourceModel).filter(SourceModel.schedule_minutes.is_not(None)).count()
    failing_sources = db.query(SourceModel).filter(SourceModel.last_run_status == "failed").count()

    return {
        "status": "ok",
        "database": "ok",
        "findings_total": findings_total,
        "sources_total": sources_total,
        "scheduled_sources": scheduled_sources,
        "failing_sources": failing_sources,
    }
