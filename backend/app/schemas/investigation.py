from datetime import datetime

from pydantic import BaseModel


class Investigation(BaseModel):
    id: str
    title: str
    target: str
    hypothesis: str
    notes: str
    related_finding_ids: list[str]
    status: str
    created_at: datetime
    updated_at: datetime


class InvestigationCreate(BaseModel):
    title: str
    target: str
    hypothesis: str = ""
    notes: str = ""
    related_finding_ids: list[str] = []
    status: str = "active"


class InvestigationUpdate(BaseModel):
    hypothesis: str = ""
    notes: str = ""
    related_finding_ids: list[str] = []
    status: str = "active"
