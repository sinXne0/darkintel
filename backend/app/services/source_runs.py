from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.source_run import SourceRunModel
from app.schemas.source_run import SourceRun


class SourceRunHistoryService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_for_source(self, source_id: str, limit: int = 5) -> list[SourceRun]:
        rows = self.db.scalars(
            select(SourceRunModel)
            .where(SourceRunModel.source_id == source_id)
            .order_by(SourceRunModel.created_at.desc())
            .limit(limit)
        ).all()
        return [
            SourceRun(
                id=row.id,
                source_id=row.source_id,
                indicator=row.indicator,
                status=row.status,
                message=row.message,
                finding_count=row.finding_count,
                created_at=row.created_at,
            )
            for row in rows
        ]
