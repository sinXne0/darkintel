from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select

from app.models.finding import FindingModel
from app.schemas.finding import (
    Finding,
    FindingDetail,
    FindingUpdate,
    Observable,
    ObservableCorrelation,
)
from sqlalchemy.orm import Session


class FindingsService:
    ALLOWED_STATUSES = {"new", "triage", "investigating", "resolved", "suppressed"}

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_findings(self) -> list[Finding]:
        findings = self.db.scalars(
            select(FindingModel).order_by(FindingModel.first_seen_at.desc())
        ).all()
        return [self._to_summary(finding) for finding in findings]

    def get_finding(self, finding_id: str) -> FindingDetail:
        finding = self.db.get(FindingModel, finding_id)
        if finding is None:
            raise HTTPException(status_code=404, detail="Finding not found")
        return self._to_detail(finding)

    def summary(self) -> dict[str, int]:
        counts = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
            "suppressed": 0,
            "active": 0,
        }
        findings = self.db.scalars(select(FindingModel)).all()
        for finding in findings:
            severity = finding.severity
            counts[severity] = counts.get(severity, 0) + 1
            if finding.status == "suppressed":
                counts["suppressed"] += 1
            else:
                counts["active"] += 1
        counts["total"] = len(findings)
        return counts

    def update_finding(self, finding_id: str, payload: FindingUpdate) -> FindingDetail:
        finding = self.db.get(FindingModel, finding_id)
        if finding is None:
            raise HTTPException(status_code=404, detail="Finding not found")
        if payload.status not in self.ALLOWED_STATUSES:
            raise HTTPException(status_code=400, detail="Unsupported finding status")

        finding.status = payload.status
        finding.analyst_note = payload.analyst_note.strip()
        finding.reviewed_at = datetime.now(timezone.utc)
        self.db.add(finding)
        self.db.commit()
        self.db.refresh(finding)
        return self._to_detail(finding)

    def _to_summary(self, finding: FindingModel) -> Finding:
        return Finding(
            id=finding.id,
            finding_type=finding.finding_type,
            title=finding.title,
            severity=finding.severity,
            confidence=finding.confidence,
            source_name=finding.source_name,
            affected_asset=finding.affected_asset,
            status=finding.status,
            first_seen_at=finding.first_seen_at,
        )

    def _to_detail(self, finding: FindingModel) -> FindingDetail:
        observables = [Observable(**item) for item in finding.observables]
        return FindingDetail(
            id=finding.id,
            finding_type=finding.finding_type,
            title=finding.title,
            summary=finding.summary,
            severity=finding.severity,
            confidence=finding.confidence,
            source_name=finding.source_name,
            affected_asset=finding.affected_asset,
            status=finding.status,
            first_seen_at=finding.first_seen_at,
            analyst_note=finding.analyst_note,
            recommended_action=finding.recommended_action,
            observables=observables,
            correlations=self._correlate_observables(finding.id, observables),
            tags=finding.tags,
            reviewed_at=finding.reviewed_at,
        )

    def _correlate_observables(
        self, finding_id: str, observables: list[Observable]
    ) -> list[ObservableCorrelation]:
        if not observables:
            return []

        related_rows = self.db.scalars(
            select(FindingModel).where(FindingModel.id != finding_id)
        ).all()
        correlations: list[ObservableCorrelation] = []

        for observable in observables:
            related_ids: list[str] = []
            for row in related_rows:
                for candidate in row.observables:
                    candidate_type = str(candidate.get("type", ""))
                    candidate_value = str(candidate.get("value", ""))
                    if candidate_type != observable.type:
                        continue
                    if candidate_value.lower() != observable.value.lower():
                        continue
                    related_ids.append(row.id)
                    break

            if not related_ids:
                continue

            correlations.append(
                ObservableCorrelation(
                    type=observable.type,
                    value=observable.value,
                    finding_count=len(related_ids) + 1,
                    related_finding_ids=related_ids,
                )
            )

        correlations.sort(key=lambda item: item.finding_count, reverse=True)
        return correlations
