from uuid import UUID

from sqlalchemy.orm import Session

from app.models.reminder import Reminder


class ReminderRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, reminder: Reminder) -> Reminder:
        self.db.add(reminder)
        self.db.flush()
        self.db.refresh(reminder)
        return reminder

    def get_by_id_for_user(self, reminder_id: UUID, user_id: UUID) -> Reminder | None:
        return (
            self.db.query(Reminder)
            .filter(Reminder.id == reminder_id, Reminder.user_id == user_id)
            .first()
        )

    def get_all_for_user(self, user_id: UUID, status: str | None = None) -> list[Reminder]:
        query = self.db.query(Reminder).filter(Reminder.user_id == user_id)
        if status:
            query = query.filter(Reminder.status == status)
        return query.order_by(Reminder.due_date.asc()).all()

    def get_active_for_user(self, user_id: UUID) -> list[Reminder]:
        return (
            self.db.query(Reminder)
            .filter(Reminder.user_id == user_id, Reminder.status != "dismissed")
            .order_by(Reminder.due_date.asc())
            .all()
        )

    def find_active_by_title(self, user_id: UUID, title: str) -> list[Reminder]:
        """Pending or sent (not yet dismissed) reminders for a user, matched loosely by title."""
        return (
            self.db.query(Reminder)
            .filter(
                Reminder.user_id == user_id,
                Reminder.status != "dismissed",
                Reminder.title.ilike(f"%{title}%"),
            )
            .all()
        )

    def find_existing(
        self,
        user_id: UUID,
        reminder_type: str,
        *,
        appliance_id: UUID | None = None,
        maintenance_record_id: UUID | None = None,
    ) -> Reminder | None:
        query = self.db.query(Reminder).filter(
            Reminder.user_id == user_id,
            Reminder.reminder_type == reminder_type,
            Reminder.status != "dismissed",
        )
        if appliance_id is not None:
            query = query.filter(Reminder.appliance_id == appliance_id)
        if maintenance_record_id is not None:
            query = query.filter(Reminder.maintenance_record_id == maintenance_record_id)
        return query.first()

    def get_due(self, *, before) -> list[Reminder]:
        return (
            self.db.query(Reminder)
            .filter(Reminder.status == "pending", Reminder.due_date <= before)
            .all()
        )

    def update(self, reminder: Reminder) -> Reminder:
        self.db.flush()
        self.db.refresh(reminder)
        return reminder

    def delete(self, reminder: Reminder) -> None:
        self.db.delete(reminder)
