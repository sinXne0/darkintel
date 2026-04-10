from datetime import datetime, timezone
from email.message import EmailMessage
import smtplib
from uuid import uuid4

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.alert import AlertModel
from app.models.finding import FindingModel


class NotificationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()

    def notify_for_findings(self, findings: list[FindingModel]) -> None:
        for finding in findings:
            if finding.status == "suppressed":
                continue
            self._send_slack_alert(finding)
            self._send_email_alert(finding)
        self.db.commit()

    def _send_slack_alert(self, finding: FindingModel) -> None:
        destination = self.settings.slack_channel
        payload = {
            "text": self._render_text(finding),
            "channel": destination,
        }
        alert = AlertModel(
            id=f"alt_{uuid4().hex[:12]}",
            finding_id=finding.id,
            channel="slack",
            destination=destination,
            delivery_status="skipped",
            payload_json=payload,
        )
        webhook = self.settings.slack_webhook_url
        if webhook:
            try:
                response = httpx.post(webhook, json=payload, timeout=10.0)
                response.raise_for_status()
                alert.delivery_status = "sent"
                alert.sent_at = datetime.now(timezone.utc)
            except Exception as exc:
                alert.delivery_status = "failed"
                alert.error_message = str(exc)
        self.db.add(alert)

    def _send_email_alert(self, finding: FindingModel) -> None:
        destination = self.settings.alert_email_to
        payload = {
            "subject": f"[darkintel] {finding.severity.upper()} {finding.finding_type}",
            "to": destination,
            "body": self._render_text(finding),
        }
        alert = AlertModel(
            id=f"alt_{uuid4().hex[:12]}",
            finding_id=finding.id,
            channel="email",
            destination=destination,
            delivery_status="skipped",
            payload_json=payload,
        )
        if self.settings.smtp_host:
            try:
                message = EmailMessage()
                message["Subject"] = str(payload["subject"])
                message["From"] = self.settings.alert_email_from
                message["To"] = destination
                message.set_content(str(payload["body"]))

                with smtplib.SMTP(self.settings.smtp_host, self.settings.smtp_port) as smtp:
                    if self.settings.smtp_use_tls:
                        smtp.starttls()
                    if self.settings.smtp_username and self.settings.smtp_password:
                        smtp.login(self.settings.smtp_username, self.settings.smtp_password)
                    smtp.send_message(message)

                alert.delivery_status = "sent"
                alert.sent_at = datetime.now(timezone.utc)
            except Exception as exc:
                alert.delivery_status = "failed"
                alert.error_message = str(exc)
        self.db.add(alert)

    def _render_text(self, finding: FindingModel) -> str:
        return (
            f"{finding.severity.upper()} {finding.finding_type}\n"
            f"Asset: {finding.affected_asset}\n"
            f"Source: {finding.source_name}\n"
            f"Title: {finding.title}\n"
            f"Action: {finding.recommended_action}"
        )
