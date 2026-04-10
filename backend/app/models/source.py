from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class SourceModel(Base):
    __tablename__ = "sources"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    category: Mapped[str] = mapped_column(String(64), index=True)
    mode: Mapped[str] = mapped_column(String(32), index=True)
    description: Mapped[str] = mapped_column(Text())
    endpoint_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    auth_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    secret_value: Mapped[str | None] = mapped_column(Text(), nullable=True)
    indicator_label: Mapped[str | None] = mapped_column(String(64), nullable=True)
    default_indicator: Mapped[str | None] = mapped_column(String(255), nullable=True)
    schedule_minutes: Mapped[int | None] = mapped_column(Integer(), nullable=True)
    last_run_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    last_run_message: Mapped[str | None] = mapped_column(Text(), nullable=True)
    last_run_at: Mapped[datetime | None] = mapped_column(DateTime(), nullable=True)
    last_success_at: Mapped[datetime | None] = mapped_column(DateTime(), nullable=True)
    last_failure_at: Mapped[datetime | None] = mapped_column(DateTime(), nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean(), default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(), default=lambda: datetime.now(UTC))
