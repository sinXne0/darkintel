from datetime import datetime

from pydantic import BaseModel


class Finding(BaseModel):
    id: str
    finding_type: str
    title: str
    severity: str
    confidence: float
    source_name: str
    affected_asset: str
    status: str
    first_seen_at: datetime


class Observable(BaseModel):
    type: str
    value: str


class ObservableCorrelation(BaseModel):
    type: str
    value: str
    finding_count: int
    related_finding_ids: list[str]


class FindingDetail(Finding):
    summary: str
    analyst_note: str
    recommended_action: str
    observables: list[Observable]
    correlations: list[ObservableCorrelation]
    tags: list[str]
    reviewed_at: datetime | None = None


class FindingUpdate(BaseModel):
    status: str
    analyst_note: str = ""
