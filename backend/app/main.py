from collections.abc import Generator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import api_router
from app.core.config import get_settings
from app.db.base import Base
from app.db.bootstrap import ensure_runtime_schema
from app.db.session import engine
from app.models import (
    AlertModel,
    FindingModel,
    InvestigationModel,
    MonitoringProfileModel,
    SourceModel,
    SourceRunModel,
    SuppressionRuleModel,
    WatchlistItemModel,
)  # noqa: F401
from app.services.monitoring_profiles import MonitoringProfileService
from app.services.sources import SourcesService
from app.services.suppression_rules import SuppressionRuleService
from app.services.watchlist import WatchlistService


settings = get_settings()


def initialize_application_state() -> None:
    Base.metadata.create_all(bind=engine)
    ensure_runtime_schema(engine)
    SourcesService().seed_defaults()
    from app.db.session import SessionLocal

    with SessionLocal() as db:
        WatchlistService(db).seed_defaults()
        SuppressionRuleService(db).seed_defaults()
        MonitoringProfileService(db)


@asynccontextmanager
async def lifespan(_: FastAPI) -> Generator[None, None, None]:
    initialize_application_state()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description=(
        "DarkIntel is a defensive dark-web recon and OSINT workbench for lawful exposure "
        "monitoring, artifact enrichment, analyst triage, and source automation."
    ),
    lifespan=lifespan,
    openapi_tags=[
        {"name": "actors", "description": "Derived actor/entity profiles based on repeated dark-web artifacts."},
        {"name": "investigations", "description": "Solo-analyst investigation workspaces for targets, hypotheses, and case notes."},
        {"name": "findings", "description": "Analyst queue, detail views, correlation, and workflow state."},
        {"name": "sources", "description": "Curated free-source integrations, schedules, and source run history."},
        {"name": "ingestion", "description": "Manual, RSS, HTML, and file ingestion endpoints for lawful data collection."},
        {"name": "monitoring-profiles", "description": "Saved analyst tracking profiles for brands, handles, onions, wallets, and related artifacts."},
        {"name": "watchlist", "description": "Tracked assets that increase finding severity and confidence when matched."},
        {"name": "suppression-rules", "description": "Noise-control rules that auto-suppress non-actionable findings during ingestion."},
        {"name": "alerts", "description": "Stored delivery records for Slack and email notification workflows."},
        {"name": "system", "description": "Operational health and service-level status for local and remote validation."},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.get(
    "/healthz",
    summary="Basic process health",
    description="Lightweight health endpoint for container and reverse-proxy checks.",
)
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
