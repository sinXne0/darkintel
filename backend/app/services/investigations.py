from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investigation import InvestigationModel
from app.schemas.investigation import Investigation, InvestigationCreate, InvestigationUpdate


class InvestigationService:
    ALLOWED_STATUSES = {"active", "paused", "closed"}

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_investigations(self) -> list[Investigation]:
        rows = self.db.scalars(
            select(InvestigationModel).order_by(InvestigationModel.updated_at.desc())
        ).all()
        return [self._to_schema(row) for row in rows]

    def create_investigation(self, payload: InvestigationCreate) -> Investigation:
        if payload.status not in self.ALLOWED_STATUSES:
            raise HTTPException(status_code=400, detail="Unsupported investigation status")
        row = InvestigationModel(
            id=f"inv_{uuid4().hex[:12]}",
            title=payload.title.strip(),
            target=payload.target.strip(),
            hypothesis=payload.hypothesis.strip(),
            notes=payload.notes.strip(),
            related_finding_ids=payload.related_finding_ids,
            status=payload.status,
        )
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return self._to_schema(row)

    def update_investigation(
        self, investigation_id: str, payload: InvestigationUpdate
    ) -> Investigation:
        row = self.db.get(InvestigationModel, investigation_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Investigation not found")
        if payload.status not in self.ALLOWED_STATUSES:
            raise HTTPException(status_code=400, detail="Unsupported investigation status")
        row.hypothesis = payload.hypothesis.strip()
        row.notes = payload.notes.strip()
        row.related_finding_ids = payload.related_finding_ids
        row.status = payload.status
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return self._to_schema(row)

    def link_finding(self, investigation_id: str, finding_id: str) -> Investigation:
        row = self.db.get(InvestigationModel, investigation_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Investigation not found")

        existing_ids = list(row.related_finding_ids or [])
        if finding_id not in existing_ids:
            existing_ids.append(finding_id)
        row.related_finding_ids = existing_ids
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return self._to_schema(row)

    def _to_schema(self, row: InvestigationModel) -> Investigation:
        return Investigation(
            id=row.id,
            title=row.title,
            target=row.target,
            hypothesis=row.hypothesis,
            notes=row.notes,
            related_finding_ids=row.related_finding_ids,
            status=row.status,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )
