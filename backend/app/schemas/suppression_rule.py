from datetime import datetime

from pydantic import BaseModel


class SuppressionRule(BaseModel):
    id: str
    name: str
    field_name: str
    match_type: str
    pattern: str
    reason: str
    enabled: bool
    created_at: datetime


class SuppressionRuleCreate(BaseModel):
    name: str
    field_name: str
    match_type: str
    pattern: str
    reason: str = ""
    enabled: bool = True


class SuppressionRuleUpdate(BaseModel):
    enabled: bool
