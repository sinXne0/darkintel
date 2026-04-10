from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.suppression_rule import SuppressionRuleModel
from app.schemas.suppression_rule import (
    SuppressionRule,
    SuppressionRuleCreate,
    SuppressionRuleUpdate,
)


class SuppressionRuleService:
    ALLOWED_FIELDS = {"title", "content", "source_name", "affected_asset"}
    ALLOWED_MATCH_TYPES = {"contains", "exact"}

    DEFAULT_RULES = [
        {
            "id": "spr_001",
            "name": "Noise: demo localhost",
            "field_name": "affected_asset",
            "match_type": "contains",
            "pattern": "localhost",
            "reason": "Suppress local demo artifacts during development.",
            "enabled": False,
        }
    ]

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_rules(self) -> list[SuppressionRule]:
        rows = self.db.scalars(
            select(SuppressionRuleModel).order_by(SuppressionRuleModel.created_at.desc())
        ).all()
        return [self._to_schema(row) for row in rows]

    def active_rules(self) -> list[SuppressionRuleModel]:
        return self.db.scalars(
            select(SuppressionRuleModel)
            .where(SuppressionRuleModel.enabled.is_(True))
            .order_by(SuppressionRuleModel.created_at.desc())
        ).all()

    def create_rule(self, payload: SuppressionRuleCreate) -> SuppressionRule:
        self._validate(payload.field_name, payload.match_type)
        existing = self.db.scalar(
            select(SuppressionRuleModel).where(SuppressionRuleModel.name == payload.name.strip())
        )
        if existing:
            raise HTTPException(status_code=409, detail="Suppression rule already exists")

        row = SuppressionRuleModel(
            id=f"spr_{uuid4().hex[:12]}",
            name=payload.name.strip(),
            field_name=payload.field_name,
            match_type=payload.match_type,
            pattern=payload.pattern.strip(),
            reason=payload.reason.strip(),
            enabled=payload.enabled,
        )
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return self._to_schema(row)

    def update_rule(self, rule_id: str, payload: SuppressionRuleUpdate) -> SuppressionRule:
        row = self.db.get(SuppressionRuleModel, rule_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Suppression rule not found")
        row.enabled = payload.enabled
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return self._to_schema(row)

    def delete_rule(self, rule_id: str) -> None:
        row = self.db.get(SuppressionRuleModel, rule_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Suppression rule not found")
        self.db.delete(row)
        self.db.commit()

    def seed_defaults(self) -> None:
        existing_names = set(self.db.scalars(select(SuppressionRuleModel.name)).all())
        added = False
        for rule in self.DEFAULT_RULES:
            if rule["name"] in existing_names:
                continue
            self.db.add(SuppressionRuleModel(**rule))
            added = True
        if added:
            self.db.commit()

    def _validate(self, field_name: str, match_type: str) -> None:
        if field_name not in self.ALLOWED_FIELDS:
            raise HTTPException(status_code=400, detail="Unsupported suppression field")
        if match_type not in self.ALLOWED_MATCH_TYPES:
            raise HTTPException(status_code=400, detail="Unsupported suppression match type")

    def _to_schema(self, row: SuppressionRuleModel) -> SuppressionRule:
        return SuppressionRule(
            id=row.id,
            name=row.name,
            field_name=row.field_name,
            match_type=row.match_type,
            pattern=row.pattern,
            reason=row.reason,
            enabled=row.enabled,
            created_at=row.created_at,
        )
