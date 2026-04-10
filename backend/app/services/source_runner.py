from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.source import SourceModel
from app.models.source_run import SourceRunModel
from app.schemas.ingestion import IngestionResult
from app.schemas.source import DueSourceRunSummary
from app.services.pipeline import PipelineService


class SourceRunnerService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.pipeline = PipelineService(db)

    def run(self, source_id: str, indicator: str) -> IngestionResult:
        source = self.db.get(SourceModel, source_id)
        if source is None:
            raise HTTPException(status_code=404, detail="Source not found")
        if source.mode != "api":
            raise HTTPException(status_code=400, detail="Only API sources are runnable here")
        if not source.enabled:
            raise HTTPException(status_code=400, detail="Source is disabled")
        if not source.endpoint_url:
            raise HTTPException(status_code=400, detail="Source endpoint is not configured")
        try:
            records = self._fetch_records(source, indicator.strip())
            result = self.pipeline.ingest_external_records(
                source_name=source.name,
                records=records,
                tags=["api", "free-source", "run"],
            )
            source.last_run_status = "success"
            source.last_run_message = (
                f"Queried {indicator.strip()} and created {result.finding_count} finding(s)."
            )
            source.last_run_at = datetime.now(UTC)
            source.last_success_at = source.last_run_at
            self.db.add(
                SourceRunModel(
                    id=f"srr_{uuid4().hex[:12]}",
                    source_id=source.id,
                    indicator=indicator.strip(),
                    status="success",
                    message=source.last_run_message,
                    finding_count=result.finding_count,
                    created_at=datetime.now(UTC),
                )
            )
            self.db.add(source)
            self.db.commit()
            return result
        except HTTPException as exc:
            source.last_run_status = "failed"
            source.last_run_message = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
            source.last_run_at = datetime.now(UTC)
            source.last_failure_at = source.last_run_at
            self.db.add(
                SourceRunModel(
                    id=f"srr_{uuid4().hex[:12]}",
                    source_id=source.id,
                    indicator=indicator.strip(),
                    status="failed",
                    message=source.last_run_message,
                    finding_count=0,
                    created_at=datetime.now(UTC),
                )
            )
            self.db.add(source)
            self.db.commit()
            raise

    def run_due_sources(self) -> DueSourceRunSummary:
        sources = self.db.query(SourceModel).filter(SourceModel.mode == "api").all()
        attempted = 0
        succeeded = 0
        failed = 0
        skipped = 0
        finding_count = 0
        now = datetime.now(UTC)

        for source in sources:
            if not source.enabled or not source.schedule_minutes or not source.default_indicator:
                skipped += 1
                continue
            if source.last_run_at and source.last_run_at > now - timedelta(minutes=source.schedule_minutes):
                skipped += 1
                continue

            attempted += 1
            try:
                result = self.run(source.id, source.default_indicator)
                succeeded += 1
                finding_count += result.finding_count
            except HTTPException:
                failed += 1

        return DueSourceRunSummary(
            attempted=attempted,
            succeeded=succeeded,
            failed=failed,
            skipped=skipped,
            finding_count=finding_count,
        )

    def _fetch_records(
        self, source: SourceModel, indicator: str
    ) -> list[dict[str, object]]:
        headers: dict[str, str] = {}
        if source.auth_type == "api_key" and source.secret_value:
            if source.name == "AlienVault OTX":
                headers["X-OTX-API-KEY"] = source.secret_value
            elif source.name == "AbuseIPDB":
                headers["Key"] = source.secret_value
                headers["Accept"] = "application/json"
        elif source.auth_type == "bearer" and source.secret_value:
            headers["Authorization"] = f"Bearer {source.secret_value}"

        try:
            with httpx.Client(timeout=20.0, headers=headers) as client:
                if source.name == "AlienVault OTX":
                    if not indicator:
                        raise HTTPException(status_code=400, detail="OTX requires a domain, IP, or URL indicator")
                    response = client.get(f"{source.endpoint_url}/indicators/domain/{indicator}/general")
                    response.raise_for_status()
                    payload = response.json()
                    pulse_count = len(payload.get("pulse_info", {}).get("pulses", []))
                    return [
                        {
                            "title": f"OTX indicator match for {indicator}",
                            "summary": f"Indicator={indicator} | reputation={payload.get('reputation')} | pulses={pulse_count}",
                            "url": f"https://otx.alienvault.com/indicator/domain/{indicator}",
                            "seen_at": datetime.now(UTC),
                        }
                    ]

                if source.name == "AbuseIPDB":
                    if not indicator:
                        raise HTTPException(status_code=400, detail="AbuseIPDB requires an IP address")
                    response = client.get(
                        f"{source.endpoint_url}/check",
                        params={"ipAddress": indicator, "maxAgeInDays": 90},
                    )
                    response.raise_for_status()
                    data = response.json().get("data", {})
                    return [
                        {
                            "title": f"AbuseIPDB report for {indicator}",
                            "summary": f"IP={indicator} | score={data.get('abuseConfidenceScore')} | country={data.get('countryCode')} | usage={data.get('usageType')}",
                            "url": "https://www.abuseipdb.com/",
                            "seen_at": datetime.now(UTC),
                        }
                    ]

                if source.name == "URLHaus":
                    if not indicator:
                        raise HTTPException(status_code=400, detail="URLHaus requires a host, domain, or URL")
                    response = client.post(
                        f"{source.endpoint_url}/host/",
                        data={"host": indicator},
                    )
                    response.raise_for_status()
                    payload = response.json()
                    urls = payload.get("urls", []) or []
                    if urls:
                        return [
                            {
                                "title": f"URLHaus host hit for {indicator}",
                                "summary": f"Host={indicator} | matches={len(urls)} | first_url={urls[0].get('url')}",
                                "url": "https://urlhaus.abuse.ch/",
                                "seen_at": datetime.now(UTC),
                            }
                        ]
                    return [
                        {
                            "title": f"URLHaus host query for {indicator}",
                            "summary": f"Host={indicator} | status={payload.get('query_status')}",
                            "url": "https://urlhaus.abuse.ch/",
                            "seen_at": datetime.now(UTC),
                        }
                    ]

                if source.name == "ThreatFox":
                    if not indicator:
                        raise HTTPException(status_code=400, detail="ThreatFox requires an IOC value")
                    response = client.post(
                        source.endpoint_url,
                        json={"query": "search_ioc", "search_term": indicator},
                    )
                    response.raise_for_status()
                    payload = response.json()
                    data = payload.get("data")
                    match_count = len(data) if isinstance(data, list) else 0
                    malware = data[0].get("malware") if match_count else None
                    return [
                        {
                            "title": f"ThreatFox IOC search for {indicator}",
                            "summary": f"IOC={indicator} | matches={match_count} | malware={malware}",
                            "url": "https://threatfox.abuse.ch/",
                            "seen_at": datetime.now(UTC),
                        }
                    ]
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Source run failed: {exc}") from exc

        raise HTTPException(status_code=400, detail="Unsupported source")
