from datetime import datetime

from pydantic import BaseModel


class Alert(BaseModel):
    id: str
    finding_id: str
    channel: str
    destination: str
    delivery_status: str
    error_message: str | None = None
    sent_at: datetime | None = None
    created_at: datetime

