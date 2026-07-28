import resend

from app.config.settings import settings


class EmailService:
    """Thin wrapper around Resend. No-ops (logs only) when no API key is configured."""

    def __init__(self):
        self.enabled = bool(settings.resend_api_key)
        if self.enabled:
            resend.api_key = settings.resend_api_key

    def send_reminder_email(self, *, to: str, subject: str, body: str) -> None:
        if not self.enabled:
            print(f"[EmailService] Resend not configured, skipping email to {to}: {subject}")
            return

        try:
            resend.Emails.send(
                {
                    "from": settings.resend_from_email,
                    "to": [to],
                    "subject": subject,
                    "html": body,
                }
            )
        except Exception as exc:
            print(f"[EmailService] Failed to send reminder email to {to}: {exc}")
