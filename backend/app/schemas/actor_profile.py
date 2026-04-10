from datetime import datetime

from pydantic import BaseModel


class ActorArtifact(BaseModel):
    type: str
    value: str


class ActorProfile(BaseModel):
    id: str
    primary_type: str
    primary_value: str
    artifacts: list[ActorArtifact]
    finding_count: int
    finding_ids: list[str]
    latest_seen_at: datetime
