from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.ingestion import IngestionResult
from app.schemas.source import DueSourceRunSummary, Source, SourceCreate, SourceRunRequest, SourceUpdate
from app.schemas.source_run import SourceRun
from app.services.source_runner import SourceRunnerService
from app.services.source_runs import SourceRunHistoryService
from app.services.sources import SourcesService


router = APIRouter()


@router.get(
    "",
    response_model=list[Source],
    summary="List sources",
    description="Return configured ingestion and free API sources with run health and schedule data.",
)
def list_sources(db: Session = Depends(get_db)) -> list[Source]:
    return SourcesService(db).list_sources()


@router.get(
    "/presets",
    summary="List supported free API presets",
    description="Return the curated catalog of supported free API integrations available in the UI.",
)
def list_source_presets(db: Session = Depends(get_db)) -> list[dict[str, str | None]]:
    return SourcesService(db).list_free_api_presets()


@router.post(
    "",
    response_model=Source,
    summary="Register a source",
    description="Create a configured source from a curated preset.",
)
def create_source(payload: SourceCreate, db: Session = Depends(get_db)) -> Source:
    return SourcesService(db).create_source(payload)


@router.patch(
    "/{source_id}",
    response_model=Source,
    summary="Update source state",
    description="Enable or disable a source and update its default scheduled indicator or cadence.",
)
def update_source(
    source_id: str, payload: SourceUpdate, db: Session = Depends(get_db)
) -> Source:
    return SourcesService(db).update_source(source_id, payload)


@router.delete(
    "/{source_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a source",
    description="Remove a registered API source and its persisted run history.",
)
def delete_source(source_id: str, db: Session = Depends(get_db)) -> Response:
    SourcesService(db).delete_source(source_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{source_id}/run",
    response_model=IngestionResult,
    summary="Run a source immediately",
    description="Execute a single source lookup with the supplied indicator and ingest the results into findings.",
)
def run_source(
    source_id: str, payload: SourceRunRequest, db: Session = Depends(get_db)
) -> IngestionResult:
    return SourceRunnerService(db).run(source_id, payload.indicator)


@router.post(
    "/run-due",
    response_model=DueSourceRunSummary,
    summary="Run due scheduled sources",
    description="Execute all enabled API sources that have a configured cadence, default indicator, and are currently due.",
)
def run_due_sources(db: Session = Depends(get_db)) -> DueSourceRunSummary:
    return SourceRunnerService(db).run_due_sources()


@router.get(
    "/{source_id}/runs",
    response_model=list[SourceRun],
    summary="List source run history",
    description="Return recent execution history for a single configured source.",
)
def list_source_runs(source_id: str, db: Session = Depends(get_db)) -> list[SourceRun]:
    return SourceRunHistoryService(db).list_for_source(source_id)
