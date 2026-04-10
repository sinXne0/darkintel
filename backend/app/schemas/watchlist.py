from datetime import datetime

from pydantic import BaseModel, Field


class WatchlistItem(BaseModel):
    id: str
    asset_type: str
    asset_value: str
    label: str
    notes: str
    enabled: bool
    created_at: datetime


class WatchlistItemCreate(BaseModel):
    asset_type: str = Field(..., examples=["email", "domain", "keyword"])
    asset_value: str
    label: str
    notes: str = ""
    enabled: bool = True
