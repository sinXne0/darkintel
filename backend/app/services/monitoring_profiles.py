from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.monitoring_profile import MonitoringProfileModel
from app.schemas.monitoring_profile import (
    MonitoringProfile,
    MonitoringProfileCreate,
    MonitoringProfileUpdate,
)
from app.schemas.watchlist import WatchlistItemCreate
from app.services.watchlist import WatchlistService


class MonitoringProfileService:
    ALLOWED_TYPES = {
        "keyword",
        "domain",
        "email",
        "telegram",
        "bitcoin_wallet",
        "pgp_fingerprint",
        "onion",
    }

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_profiles(self) -> list[MonitoringProfile]:
        rows = self.db.scalars(
            select(MonitoringProfileModel).order_by(MonitoringProfileModel.created_at.desc())
        ).all()
        return [self._to_schema(row) for row in rows]

    def create_profile(self, payload: MonitoringProfileCreate) -> MonitoringProfile:
        artifact_type = payload.artifact_type.lower().strip()
        pattern = payload.pattern.strip().lower()
        if artifact_type not in self.ALLOWED_TYPES:
            raise HTTPException(status_code=400, detail="Unsupported monitoring artifact type")
        if payload.cadence_minutes < 5:
            raise HTTPException(status_code=400, detail="Cadence must be at least 5 minutes")
        existing = self.db.scalar(
            select(MonitoringProfileModel).where(MonitoringProfileModel.pattern == pattern)
        )
        if existing:
            raise HTTPException(status_code=409, detail="Monitoring profile already exists")

        row = MonitoringProfileModel(
            id=f"mpr_{uuid4().hex[:12]}",
            name=payload.name.strip(),
            artifact_type=artifact_type,
            pattern=pattern,
            cadence_minutes=payload.cadence_minutes,
            notes=payload.notes.strip(),
            enabled=payload.enabled,
        )
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        self._ensure_watchlist_entry(row)
        return self._to_schema(row)

    def update_profile(
        self, profile_id: str, payload: MonitoringProfileUpdate
    ) -> MonitoringProfile:
        row = self.db.get(MonitoringProfileModel, profile_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Monitoring profile not found")
        if payload.cadence_minutes < 5:
            raise HTTPException(status_code=400, detail="Cadence must be at least 5 minutes")

        row.enabled = payload.enabled
        row.cadence_minutes = payload.cadence_minutes
        row.notes = payload.notes.strip()
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        self._ensure_watchlist_entry(row)
        return self._to_schema(row)

    def _ensure_watchlist_entry(self, row: MonitoringProfileModel) -> None:
        WatchlistService(self.db).create_item_if_missing(
            WatchlistItemCreate(
                asset_type=row.artifact_type,
                asset_value=row.pattern,
                label=row.name,
                notes=row.notes,
                enabled=row.enabled,
            )
        )

    def _to_schema(self, row: MonitoringProfileModel) -> MonitoringProfile:
        return MonitoringProfile(
            id=row.id,
            name=row.name,
            artifact_type=row.artifact_type,
            pattern=row.pattern,
            cadence_minutes=row.cadence_minutes,
            notes=row.notes,
            enabled=row.enabled,
            created_at=row.created_at,
        )
