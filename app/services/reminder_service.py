from datetime import datetime
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.reminder import Reminder
from app.repositories.reminder_repository import ReminderRepository
from app.schemas.reminder import ReminderCreate, ReminderUpdate


class ReminderService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = ReminderRepository(db)

    def create(self, reminder_data: ReminderCreate, user_id: UUID) -> Reminder:
        db_reminder = Reminder(user_id=user_id, status="pending", **reminder_data.model_dump())
        reminder = self.repository.create(db_reminder)
        try:
            self.db.commit()
            self.db.refresh(reminder)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
        return reminder

    def get_by_id(self, reminder_id: UUID, user_id: UUID) -> Reminder:
        reminder = self.repository.get_by_id_for_user(reminder_id, user_id)
        if reminder is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reminder not found",
            )
        return reminder

    def get_all(self, user_id: UUID, status_filter: str | None = None) -> list[Reminder]:
        return self.repository.get_all_for_user(user_id, status=status_filter)

    def get_active(self, user_id: UUID) -> list[Reminder]:
        return self.repository.get_active_for_user(user_id)

    def find_active_by_title(self, user_id: UUID, title: str) -> list[Reminder]:
        return self.repository.find_active_by_title(user_id, title)

    def find_existing(
        self,
        user_id: UUID,
        reminder_type: str,
        *,
        appliance_id: UUID | None = None,
        maintenance_record_id: UUID | None = None,
    ) -> Reminder | None:
        return self.repository.find_existing(
            user_id,
            reminder_type,
            appliance_id=appliance_id,
            maintenance_record_id=maintenance_record_id,
        )

    def get_due(self, before: datetime | None = None) -> list[Reminder]:
        return self.repository.get_due(before=before or datetime.utcnow())

    def update(self, reminder_id: UUID, reminder_data: ReminderUpdate, user_id: UUID) -> Reminder:
        db_reminder = self.get_by_id(reminder_id, user_id)
        update_data = reminder_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_reminder, field, value)
        try:
            reminder = self.repository.update(db_reminder)
            self.db.commit()
            self.db.refresh(reminder)
            return reminder
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )

    def dismiss(self, reminder_id: UUID, user_id: UUID) -> Reminder:
        return self.update(reminder_id, ReminderUpdate(status="dismissed"), user_id)

    def mark_sent(self, reminder: Reminder) -> Reminder:
        reminder.status = "sent"
        reminder.sent_at = datetime.utcnow()
        try:
            self.repository.update(reminder)
            self.db.commit()
            self.db.refresh(reminder)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
        return reminder
