from datetime import datetime

from sqlalchemy.orm import Session

from app.models.reminder import Reminder
from app.repositories.reminder_repository import ReminderRepository
from app.services.email_service import EmailService


class ReminderDeliveryService:
    """
    Sends every 'pending' Reminder whose due_date has arrived: an email via
    Resend, and marks it 'sent' so it becomes a visible in-app notification.
    """

    def __init__(self, db: Session, email_service: EmailService | None = None):
        self.db = db
        self.repository = ReminderRepository(db)
        self.email_service = email_service or EmailService()

    def deliver_due(self, *, now: datetime | None = None) -> int:
        now = now or datetime.utcnow()
        due = self.repository.get_due(before=now)

        for reminder in due:
            self._deliver(reminder)

        return len(due)

    def _deliver(self, reminder: Reminder) -> None:
        user = reminder.user
        if user and user.email:
            self.email_service.send_reminder_email(
                to=user.email,
                subject=f"Reminder: {reminder.title}",
                body=f"<p>This is a reminder: <strong>{reminder.title}</strong>.</p>",
            )

        reminder.status = "sent"
        reminder.sent_at = datetime.utcnow()
        self.repository.update(reminder)
        self.db.commit()
