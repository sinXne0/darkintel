from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.watchlist import WatchlistItemModel
from app.schemas.watchlist import WatchlistItem, WatchlistItemCreate


class WatchlistService:
    DEFAULT_ITEMS = [
        {
            "id": "wli_001",
            "asset_type": "domain",
            "asset_value": "example.com",
            "label": "Primary domain",
            "notes": "Replace with your real monitored domain.",
            "enabled": True,
        },
        {
            "id": "wli_002",
            "asset_type": "email",
            "asset_value": "security@example.com",
            "label": "Security mailbox",
            "notes": "High-signal mailbox for testing.",
            "enabled": True,
        },
    ]

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_items(self) -> list[WatchlistItem]:
        items = self.db.scalars(
            select(WatchlistItemModel).order_by(WatchlistItemModel.created_at.desc())
        ).all()
        return [self._to_schema(item) for item in items]

    def create_item(self, payload: WatchlistItemCreate) -> WatchlistItem:
        item = WatchlistItemModel(
            id=f"wli_{uuid4().hex[:12]}",
            asset_type=payload.asset_type.lower(),
            asset_value=payload.asset_value.lower(),
            label=payload.label,
            notes=payload.notes,
            enabled=payload.enabled,
        )
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return self._to_schema(item)

    def create_item_if_missing(self, payload: WatchlistItemCreate) -> WatchlistItem:
        existing = self.db.scalar(
            select(WatchlistItemModel).where(
                WatchlistItemModel.asset_value == payload.asset_value.lower()
            )
        )
        if existing:
            if existing.enabled != payload.enabled:
                existing.enabled = payload.enabled
                self.db.add(existing)
                self.db.commit()
                self.db.refresh(existing)
            return self._to_schema(existing)
        return self.create_item(payload)

    def seed_defaults(self) -> None:
        existing = set(
            self.db.scalars(select(WatchlistItemModel.asset_value)).all()
        )
        changed = False
        for item in self.DEFAULT_ITEMS:
            if item["asset_value"] in existing:
                continue
            self.db.add(WatchlistItemModel(**item))
            changed = True
        if changed:
            self.db.commit()

    def active_items(self) -> list[WatchlistItemModel]:
        return self.db.scalars(
            select(WatchlistItemModel).where(WatchlistItemModel.enabled.is_(True))
        ).all()

    def _to_schema(self, item: WatchlistItemModel) -> WatchlistItem:
        return WatchlistItem(
            id=item.id,
            asset_type=item.asset_type,
            asset_value=item.asset_value,
            label=item.label,
            notes=item.notes,
            enabled=item.enabled,
            created_at=item.created_at,
        )
