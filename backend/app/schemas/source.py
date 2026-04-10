from pydantic import BaseModel


class Source(BaseModel):
    id: str
    name: str
    category: str
    enabled: bool
    mode: str
    description: str
    endpoint_url: str | None = None
    auth_type: str | None = None
    has_secret: bool = False
    indicator_label: str | None = None
    default_indicator: str | None = None
    schedule_minutes: int | None = None
    last_run_status: str | None = None
    last_run_message: str | None = None
    last_run_at: str | None = None
    last_success_at: str | None = None
    last_failure_at: str | None = None
    next_run_at: str | None = None


class SourceCreate(BaseModel):
    preset_key: str
    name: str
    category: str
    description: str
    endpoint_url: str | None = None
    auth_type: str | None = None
    secret_value: str | None = None
    enabled: bool = True


class SourceRunRequest(BaseModel):
    indicator: str


class SourceUpdate(BaseModel):
    enabled: bool
    default_indicator: str | None = None
    schedule_minutes: int | None = None


class DueSourceRunSummary(BaseModel):
    attempted: int
    succeeded: int
    failed: int
    skipped: int
    finding_count: int
