from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl


class IngestionRequest(BaseModel):
    source_name: str = Field(..., examples=["manual_import"])
    content: str
    content_type: str = Field(default="text/plain")


class IngestionResult(BaseModel):
    source_name: str
    finding_count: int
    normalized_at: datetime
    preview_titles: list[str]
    finding_ids: list[str] = []


class URLIngestionRequest(BaseModel):
    url: HttpUrl
    source_name: str | None = None
