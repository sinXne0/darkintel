from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.alert import AlertModel
from app.schemas.alert import Alert


class AlertsService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_alerts(self) -> list[Alert]:
        alerts = self.db.scalars(
            select(AlertModel).order_by(AlertModel.created_at.desc())
        ).all()
        return [
            Alert(
                id=alert.id,
                finding_id=alert.finding_id,
                channel=alert.channel,
                destination=alert.destination,
                delivery_status=alert.delivery_status,
                error_message=alert.error_message,
                sent_at=alert.sent_at,
                created_at=alert.created_at,
            )
            for alert in alerts
        ]
