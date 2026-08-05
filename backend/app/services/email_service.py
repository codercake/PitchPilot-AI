"""
PitchPilot AI — Email Sending Service

Config-driven SMTP delivery. Sends happen inside Celery workers (off the
request path), so the stdlib blocking smtplib is the right fit — no extra
provider SDK or async dependency required.
"""

import smtplib
from email.message import EmailMessage as EmlMsg
from typing import Optional

from app.core.config import get_settings

settings = get_settings()


class EmailSendResult:
    __slots__ = ("success", "error_message")

    def __init__(self, success: bool, error_message: Optional[str] = None):
        self.success = success
        self.error_message = error_message


class EmailService:
    def send(
        self,
        to_email: str,
        subject: str,
        body: str,
        html: Optional[str] = None,
    ) -> EmailSendResult:
        """
        Send a single email over SMTP.

        Returns EmailSendResult; when EMAIL_SENDING_ENABLED is false the
        send is skipped (success=True) so records are still created without
        requiring live SMTP credentials.
        """
        if not settings.EMAIL_SENDING_ENABLED:
            return EmailSendResult(success=True)

        if not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD:
            return EmailSendResult(success=False, error_message="SMTP credentials not configured")

        try:
            msg = EmlMsg()
            msg["Subject"] = subject
            msg["From"] = (
                f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM_EMAIL or settings.SMTP_USERNAME}>"
            )
            msg["To"] = to_email
            msg.set_content(body)
            if html:
                msg.add_alternative(html, subtype="html")

            if settings.SMTP_USE_SSL:
                with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                    server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                    if settings.SMTP_USE_TLS:
                        server.starttls()
                    server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                    server.send_message(msg)

            return EmailSendResult(success=True)
        except Exception as e:  # noqa: BLE001 - record any provider error
            return EmailSendResult(success=False, error_message=str(e))


email_service = EmailService()
