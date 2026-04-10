from app.schemas.ingestion import IngestionRequest
from app.services.pipeline import PipelineService
from app.db.session import SessionLocal


def simulate_ingestion_job(source_name: str, content: str) -> dict[str, object]:
    with SessionLocal() as db:
        result = PipelineService(db).simulate(
            IngestionRequest(
                source_name=source_name,
                content=content,
                content_type="text/plain",
            )
        )
    return result.model_dump()
