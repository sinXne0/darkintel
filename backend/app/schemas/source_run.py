from datetime import datetime

from pydantic import BaseModel


class SourceRun(BaseModel):
    id: str
    source_id: str
    indicator: str
    status: str
    message: str
    finding_count: int
    created_at: datetime
