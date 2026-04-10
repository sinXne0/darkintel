from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class SuppressionRuleModel(Base):
    __tablename__ = "suppression_rules"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    field_name: Mapped[str] = mapped_column(String(32), index=True)
    match_type: Mapped[str] = mapped_column(String(16), index=True)
    pattern: Mapped[str] = mapped_column(String(255), index=True)
    reason: Mapped[str] = mapped_column(Text(), default="")
    enabled: Mapped[bool] = mapped_column(Boolean(), default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(), default=lambda: datetime.now(UTC))
