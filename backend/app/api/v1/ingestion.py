from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.ingestion import IngestionRequest, IngestionResult, URLIngestionRequest
from app.services.pipeline import PipelineService


router = APIRouter()


@router.post(
    "/simulate",
    response_model=IngestionResult,
    summary="Ingest analyst-supplied text",
    description="Parse pasted text, JSON, or CSV-style content into findings for triage and enrichment.",
)
def simulate_ingestion(
    payload: IngestionRequest, db: Session = Depends(get_db)
) -> IngestionResult:
    return PipelineService(db).simulate(payload)


@router.post(
    "/rss",
    response_model=IngestionResult,
    summary="Ingest an RSS or Atom feed",
    description="Fetch and normalize a lawful RSS/Atom feed into findings.",
)
def ingest_rss(
    payload: URLIngestionRequest, db: Session = Depends(get_db)
) -> IngestionResult:
    return PipelineService(db).ingest_rss(payload)


@router.post(
    "/html",
    response_model=IngestionResult,
    summary="Ingest a public HTML page",
    description="Fetch and normalize public HTML metadata into findings.",
)
def ingest_html(
    payload: URLIngestionRequest, db: Session = Depends(get_db)
) -> IngestionResult:
    return PipelineService(db).ingest_html(payload)


@router.post(
    "/upload",
    response_model=IngestionResult,
    summary="Upload analyst evidence",
    description="Upload CSV, JSON, or plain-text evidence and convert it into findings.",
)
async def upload_ingestion(
    file: UploadFile = File(...),
    source_name: str = Form(default="manual_upload"),
    db: Session = Depends(get_db),
) -> IngestionResult:
    content_bytes = await file.read()
    text = content_bytes.decode("utf-8", errors="ignore")
    content_type = file.content_type or _guess_content_type(file.filename or "")
    payload = IngestionRequest(
        source_name=source_name,
        content=text,
        content_type=content_type,
    )
    return PipelineService(db).simulate(payload)


def _guess_content_type(filename: str) -> str:
    if filename.endswith(".json"):
        return "application/json"
    if filename.endswith(".csv"):
        return "text/csv"
    return "text/plain"
