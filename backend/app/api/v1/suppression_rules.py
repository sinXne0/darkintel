from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.suppression_rule import (
    SuppressionRule,
    SuppressionRuleCreate,
    SuppressionRuleUpdate,
)
from app.services.suppression_rules import SuppressionRuleService


router = APIRouter()


@router.get("", response_model=list[SuppressionRule])
def list_suppression_rules(db: Session = Depends(get_db)) -> list[SuppressionRule]:
    return SuppressionRuleService(db).list_rules()


@router.post("", response_model=SuppressionRule)
def create_suppression_rule(
    payload: SuppressionRuleCreate, db: Session = Depends(get_db)
) -> SuppressionRule:
    return SuppressionRuleService(db).create_rule(payload)


@router.patch("/{rule_id}", response_model=SuppressionRule)
def update_suppression_rule(
    rule_id: str, payload: SuppressionRuleUpdate, db: Session = Depends(get_db)
) -> SuppressionRule:
    return SuppressionRuleService(db).update_rule(rule_id, payload)


@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_suppression_rule(rule_id: str, db: Session = Depends(get_db)) -> Response:
    SuppressionRuleService(db).delete_rule(rule_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
