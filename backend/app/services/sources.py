from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from uuid import uuid4

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.source import SourceModel
from app.models.source_run import SourceRunModel
from app.schemas.source import Source, SourceCreate, SourceUpdate


class SourcesService:
    FREE_API_PRESETS = {
        "alienvault_otx": {
            "name": "AlienVault OTX",
            "category": "threat_intel",
            "description": "Free OTX pulses and indicator enrichment.",
            "endpoint_url": "https://otx.alienvault.com/api/v1",
            "auth_type": "api_key",
            "indicator_label": "Domain",
        },
        "abuseipdb": {
            "name": "AbuseIPDB",
            "category": "reputation",
            "description": "Free IP abuse reputation and reporting lookups.",
            "endpoint_url": "https://api.abuseipdb.com/api/v2",
            "auth_type": "api_key",
            "indicator_label": "IP address",
        },
        "urlhaus": {
            "name": "URLHaus",
            "category": "malware",
            "description": "Free malicious URL and payload intelligence.",
            "endpoint_url": "https://urlhaus-api.abuse.ch/v1",
            "auth_type": None,
            "indicator_label": "Host or URL",
        },
        "threatfox": {
            "name": "ThreatFox",
            "category": "ioc_feed",
            "description": "Free IOC intelligence from abuse.ch ThreatFox.",
            "endpoint_url": "https://threatfox-api.abuse.ch/api/v1",
            "auth_type": None,
            "indicator_label": "IOC value",
        },
    }

    DEFAULT_SOURCES = [
        {
            "id": "src_001",
            "name": "manual_import",
            "category": "file_import",
            "enabled": True,
            "mode": "manual",
            "description": "Analyst-supplied CSV, JSON, or pasted content.",
            "endpoint_url": None,
            "auth_type": None,
            "secret_value": None,
            "indicator_label": None,
            "default_indicator": None,
            "schedule_minutes": None,
            "last_run_status": None,
            "last_run_message": None,
            "last_run_at": None,
        },
        {
            "id": "src_002",
            "name": "rss_feed",
            "category": "feed",
            "enabled": True,
            "mode": "rss",
            "description": "Public RSS or Atom source for free-stack ingestion.",
            "endpoint_url": None,
            "auth_type": None,
            "secret_value": None,
            "indicator_label": None,
            "default_indicator": None,
            "schedule_minutes": None,
            "last_run_status": None,
            "last_run_message": None,
            "last_run_at": None,
        },
        {
            "id": "src_003",
            "name": "html_metadata",
            "category": "scrape",
            "enabled": True,
            "mode": "html",
            "description": "Authorized HTML metadata collection from public pages.",
            "endpoint_url": None,
            "auth_type": None,
            "secret_value": None,
            "indicator_label": None,
            "default_indicator": None,
            "schedule_minutes": None,
            "last_run_status": None,
            "last_run_message": None,
            "last_run_at": None,
        },
    ]

    def __init__(self, db: Session | None = None) -> None:
        self.db = db

    def list_sources(self) -> list[Source]:
        if self.db is None:
            return [Source(**source) for source in self.DEFAULT_SOURCES]
        sources = self.db.scalars(select(SourceModel).order_by(SourceModel.name.asc())).all()
        return [
            Source(
                id=source.id,
                name=source.name,
                category=source.category,
                enabled=source.enabled,
                mode=source.mode,
                description=source.description,
                endpoint_url=source.endpoint_url,
                auth_type=source.auth_type,
                has_secret=bool(source.secret_value),
                indicator_label=source.indicator_label,
                default_indicator=source.default_indicator,
                schedule_minutes=source.schedule_minutes,
                last_run_status=source.last_run_status,
                last_run_message=source.last_run_message,
                last_run_at=source.last_run_at.isoformat() if source.last_run_at else None,
                last_success_at=source.last_success_at.isoformat() if source.last_success_at else None,
                last_failure_at=source.last_failure_at.isoformat() if source.last_failure_at else None,
                next_run_at=self._next_run_at(source),
            )
            for source in sources
        ]

    def create_source(self, payload: SourceCreate) -> Source:
        preset = self.FREE_API_PRESETS.get(payload.preset_key)
        if preset is None:
            raise HTTPException(status_code=400, detail="Unsupported source preset")

        if self.db.scalar(
            select(SourceModel).where(SourceModel.name == preset["name"])
        ):
            raise HTTPException(status_code=409, detail="Source already exists")

        source = SourceModel(
            id=f"src_{uuid4().hex[:12]}",
            name=preset["name"],
            category=str(preset["category"]),
            enabled=payload.enabled,
            mode="api",
            description=payload.description or str(preset["description"]),
            endpoint_url=payload.endpoint_url or str(preset["endpoint_url"]),
            auth_type=payload.auth_type if payload.auth_type is not None else preset["auth_type"],
            secret_value=payload.secret_value,
            indicator_label=str(preset["indicator_label"]),
            default_indicator=None,
            schedule_minutes=None,
        )
        self.db.add(source)
        self.db.commit()
        self.db.refresh(source)
        return Source(
            id=source.id,
            name=source.name,
            category=source.category,
            enabled=source.enabled,
            mode=source.mode,
            description=source.description,
            endpoint_url=source.endpoint_url,
            auth_type=source.auth_type,
            has_secret=bool(source.secret_value),
            indicator_label=source.indicator_label,
            default_indicator=source.default_indicator,
            schedule_minutes=source.schedule_minutes,
            last_run_status=source.last_run_status,
            last_run_message=source.last_run_message,
            last_run_at=source.last_run_at.isoformat() if source.last_run_at else None,
            last_success_at=source.last_success_at.isoformat() if source.last_success_at else None,
            last_failure_at=source.last_failure_at.isoformat() if source.last_failure_at else None,
            next_run_at=self._next_run_at(source),
        )

    def update_source(self, source_id: str, payload: SourceUpdate) -> Source:
        source = self._get_source(source_id)
        source.enabled = payload.enabled
        source.default_indicator = payload.default_indicator.strip() if payload.default_indicator else None
        if payload.schedule_minutes is not None and payload.schedule_minutes < 5:
            raise HTTPException(status_code=400, detail="Schedule must be at least 5 minutes")
        source.schedule_minutes = payload.schedule_minutes
        self.db.add(source)
        self.db.commit()
        self.db.refresh(source)
        return self._to_schema(source)

    def delete_source(self, source_id: str) -> None:
        source = self._get_source(source_id)
        if source.mode != "api":
            raise HTTPException(
                status_code=400,
                detail="Only registered free API sources can be removed",
            )
        self.db.execute(delete(SourceRunModel).where(SourceRunModel.source_id == source.id))
        self.db.delete(source)
        self.db.commit()

    def list_free_api_presets(self) -> list[dict[str, str | None]]:
        return [
            {
                "key": key,
                "name": str(value["name"]),
                "category": str(value["category"]),
                "description": str(value["description"]),
                "endpoint_url": str(value["endpoint_url"]),
                "auth_type": value["auth_type"],
                "indicator_label": str(value["indicator_label"]),
            }
            for key, value in self.FREE_API_PRESETS.items()
        ]

    def seed_defaults(self) -> None:
        if self.db is None:
            from app.db.session import SessionLocal

            with SessionLocal() as db:
                self._seed_into(db)
            return
        self._seed_into(self.db)

    def _seed_into(self, db: Session) -> None:
        existing_names = set(db.scalars(select(SourceModel.name)).all())
        added = False
        for source in self.DEFAULT_SOURCES:
            if source["name"] in existing_names:
                continue
            db.add(SourceModel(**source))
            added = True
        if added:
            db.commit()

    def _get_source(self, source_id: str) -> SourceModel:
        source = self.db.get(SourceModel, source_id)
        if source is None:
            raise HTTPException(status_code=404, detail="Source not found")
        return source

    def _to_schema(self, source: SourceModel) -> Source:
        return Source(
            id=source.id,
            name=source.name,
            category=source.category,
            enabled=source.enabled,
            mode=source.mode,
            description=source.description,
            endpoint_url=source.endpoint_url,
            auth_type=source.auth_type,
            has_secret=bool(source.secret_value),
            indicator_label=source.indicator_label,
            default_indicator=source.default_indicator,
            schedule_minutes=source.schedule_minutes,
            last_run_status=source.last_run_status,
            last_run_message=source.last_run_message,
            last_run_at=source.last_run_at.isoformat() if source.last_run_at else None,
            last_success_at=source.last_success_at.isoformat() if source.last_success_at else None,
            last_failure_at=source.last_failure_at.isoformat() if source.last_failure_at else None,
            next_run_at=self._next_run_at(source),
        )

    def _next_run_at(self, source: SourceModel) -> str | None:
        if source.mode != "api" or not source.enabled or not source.schedule_minutes:
            return None
        base = source.last_run_at or datetime.now(UTC)
        return (base + timedelta(minutes=source.schedule_minutes)).isoformat()
