from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.alert import Alert
from app.services.alerts import AlertsService


router = APIRouter()


@router.get("", response_model=list[Alert])
def list_alerts(db: Session = Depends(get_db)) -> list[Alert]:
    return AlertsService(db).list_alerts()

