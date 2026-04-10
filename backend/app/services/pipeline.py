from datetime import datetime, timezone
import csv
import io
import json
import re
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.collectors.html import HTMLMetadataCollector
from app.collectors.rss import RSSCollector
from app.models.finding import FindingModel
from app.schemas.ingestion import IngestionRequest, IngestionResult, URLIngestionRequest
from app.services.classifier import FindingClassifier
from app.services.notifiers import NotificationService
from app.services.sources import SourcesService
from app.services.suppression_rules import SuppressionRuleService
from app.services.watchlist import WatchlistService


class PipelineService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.classifier = FindingClassifier()
        self.watchlist = WatchlistService(db)
        self.suppression_rules = SuppressionRuleService(db)

    def simulate(self, payload: IngestionRequest) -> IngestionResult:
        SourcesService(self.db).seed_defaults()
        self.watchlist.seed_defaults()
        candidates = self._parse_candidates(payload)
        preview_titles = [f"Parsed candidate: {item[:72]}" for item in candidates[:5]]
        created_findings: list[FindingModel] = []
        for item in candidates:
            finding = self._build_finding(payload.source_name, item)
            self.db.add(finding)
            created_findings.append(finding)
        self.db.commit()
        NotificationService(self.db).notify_for_findings(created_findings)
        return IngestionResult(
            source_name=payload.source_name,
            finding_count=len(candidates),
            normalized_at=datetime.now(timezone.utc),
            preview_titles=preview_titles,
            finding_ids=[finding.id for finding in created_findings],
        )

    def ingest_rss(self, payload: URLIngestionRequest) -> IngestionResult:
        collector = RSSCollector(str(payload.url))
        try:
            records = collector.dedup(collector.normalize(collector.parse(collector.fetch())))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"RSS ingestion failed: {exc}") from exc
        return self._ingest_collector_records(
            source_name=payload.source_name or collector.name,
            records=records,
            tags=["rss", "free-source"],
        )

    def ingest_html(self, payload: URLIngestionRequest) -> IngestionResult:
        collector = HTMLMetadataCollector(str(payload.url))
        try:
            records = collector.dedup(collector.normalize(collector.parse(collector.fetch())))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"HTML ingestion failed: {exc}") from exc
        return self._ingest_collector_records(
            source_name=payload.source_name or collector.name,
            records=records,
            tags=["html", "free-source"],
        )

    def ingest_external_records(
        self, source_name: str, records: list[dict[str, object]], tags: list[str]
    ) -> IngestionResult:
        return self._ingest_collector_records(
            source_name=source_name,
            records=records,
            tags=tags,
        )

    def _parse_candidates(self, payload: IngestionRequest) -> list[str]:
        content_type = payload.content_type.lower()
        if "json" in content_type:
            return self._parse_json(payload.content)
        if "csv" in content_type:
            return self._parse_csv(payload.content)
        return [
            item.strip()
            for item in re.split(r"[\n\r]+", payload.content)
            if item.strip()
        ]

    def _parse_json(self, content: str) -> list[str]:
        data = json.loads(content)
        if isinstance(data, list):
            return [self._stringify_json_item(item) for item in data]
        return [self._stringify_json_item(data)]

    def _parse_csv(self, content: str) -> list[str]:
        reader = csv.DictReader(io.StringIO(content))
        rows = [" | ".join(f"{key}={value}" for key, value in row.items()) for row in reader]
        return [row for row in rows if row.strip()]

    def _stringify_json_item(self, item: object) -> str:
        if isinstance(item, dict):
            return " | ".join(f"{key}={value}" for key, value in item.items())
        return str(item)

    def _build_finding(self, source_name: str, content: str) -> FindingModel:
        finding_type, severity, confidence, recommended_action, observables, asset = self.classifier.classify(content)
        severity, confidence, asset, watchlist_tags = self._apply_watchlist_matches(
            content=content,
            observables=observables,
            severity=severity,
            confidence=confidence,
            fallback_asset=asset,
        )
        status, suppression_tags, suppression_note = self._apply_suppression_rules(
            source_name=source_name,
            title=content[:120],
            content=content,
            affected_asset=asset,
        )
        return FindingModel(
            id=f"fdg_{uuid4().hex[:12]}",
            finding_type=finding_type,
            title=content[:120],
            summary=content,
            severity=severity,
            confidence=confidence,
            source_name=source_name,
            affected_asset=asset,
            status=status,
            analyst_note=suppression_note,
            recommended_action=recommended_action,
            observables=observables,
            tags=["manual-import", source_name] + watchlist_tags + suppression_tags,
            first_seen_at=datetime.now(timezone.utc),
        )

    def _ingest_collector_records(
        self, source_name: str, records: list[dict[str, object]], tags: list[str]
    ) -> IngestionResult:
        SourcesService(self.db).seed_defaults()
        self.watchlist.seed_defaults()
        created_findings: list[FindingModel] = []
        preview_titles: list[str] = []
        for record in records:
            content = self._record_to_content(record)
            finding = self._build_finding(source_name, content)
            finding.title = str(record.get("title", finding.title))[:120]
            finding.summary = content
            existing_tags = list(finding.tags)
            finding.tags = list(dict.fromkeys(tags + [source_name] + existing_tags))
            seen_at = record.get("seen_at")
            if isinstance(seen_at, datetime):
                finding.first_seen_at = seen_at
            self.db.add(finding)
            created_findings.append(finding)
            preview_titles.append(finding.title)
        self.db.commit()
        NotificationService(self.db).notify_for_findings(created_findings)
        return IngestionResult(
            source_name=source_name,
            finding_count=len(created_findings),
            normalized_at=datetime.now(timezone.utc),
            preview_titles=preview_titles[:5],
            finding_ids=[finding.id for finding in created_findings],
        )

    def _record_to_content(self, record: dict[str, object]) -> str:
        parts = [
            str(record.get("title", "")).strip(),
            str(record.get("summary", "")).strip(),
            str(record.get("url", "")).strip(),
        ]
        return " | ".join(part for part in parts if part)

    def _apply_watchlist_matches(
        self,
        content: str,
        observables: list[dict[str, str]],
        severity: str,
        confidence: float,
        fallback_asset: str,
    ) -> tuple[str, float, str, list[str]]:
        matches: list[str] = []
        affected_asset = fallback_asset
        lowered_content = content.lower()

        for item in self.watchlist.active_items():
            item_value = item.asset_value.lower()
            observable_hit = any(
                observable["value"].lower() == item_value for observable in observables
            )
            text_hit = item_value in lowered_content
            if not (observable_hit or text_hit):
                continue
            matches.append(f"watchlist:{item.asset_type}")
            affected_asset = item.asset_value

        if not matches:
            return severity, confidence, affected_asset, []

        normalized_tags = list(dict.fromkeys(matches))
        severity_rank = {"low": 0, "medium": 1, "high": 2, "critical": 3}
        upgraded = "high" if severity_rank[severity] < severity_rank["high"] else severity
        return upgraded, min(confidence + 0.15, 0.99), affected_asset, normalized_tags

    def _apply_suppression_rules(
        self,
        source_name: str,
        title: str,
        content: str,
        affected_asset: str,
    ) -> tuple[str, list[str], str]:
        haystacks = {
            "source_name": source_name.lower(),
            "title": title.lower(),
            "content": content.lower(),
            "affected_asset": affected_asset.lower(),
        }

        matched_names: list[str] = []
        matched_reason = ""
        for rule in self.suppression_rules.active_rules():
            candidate = haystacks.get(rule.field_name, "")
            pattern = rule.pattern.lower()
            is_match = pattern in candidate if rule.match_type == "contains" else candidate == pattern
            if not is_match:
                continue
            matched_names.append(f"suppression:{rule.name}")
            if rule.reason and not matched_reason:
                matched_reason = rule.reason

        if not matched_names:
            return "new", [], ""

        note = f"Auto-suppressed during ingestion. {matched_reason}".strip()
        return "suppressed", matched_names, note
