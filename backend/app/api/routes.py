from fastapi import APIRouter

from app.api.v1 import actors, alerts, findings, ingestion, investigations, monitoring_profiles, sources, suppression_rules, system, watchlist


api_router = APIRouter()
api_router.include_router(actors.router, prefix="/v1/actors", tags=["actors"])
api_router.include_router(investigations.router, prefix="/v1/investigations", tags=["investigations"])
api_router.include_router(findings.router, prefix="/v1/findings", tags=["findings"])
api_router.include_router(sources.router, prefix="/v1/sources", tags=["sources"])
api_router.include_router(ingestion.router, prefix="/v1/ingestion", tags=["ingestion"])
api_router.include_router(alerts.router, prefix="/v1/alerts", tags=["alerts"])
api_router.include_router(watchlist.router, prefix="/v1/watchlist", tags=["watchlist"])
api_router.include_router(
    monitoring_profiles.router, prefix="/v1/monitoring-profiles", tags=["monitoring-profiles"]
)
api_router.include_router(
    suppression_rules.router, prefix="/v1/suppression-rules", tags=["suppression-rules"]
)
api_router.include_router(system.router, prefix="/v1/system", tags=["system"])
