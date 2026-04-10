from datetime import datetime

from pydantic import BaseModel


class MonitoringProfile(BaseModel):
    id: str
    name: str
    artifact_type: str
    pattern: str
    cadence_minutes: int
    notes: str
    enabled: bool
    created_at: datetime


class MonitoringProfileCreate(BaseModel):
    name: str
    artifact_type: str
    pattern: str
    cadence_minutes: int = 60
    notes: str = ""
    enabled: bool = True


class MonitoringProfileUpdate(BaseModel):
    enabled: bool
    cadence_minutes: int = 60
    notes: str = ""
