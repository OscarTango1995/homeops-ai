from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.appliance import Appliance
from app.models.home import Home
from app.models.maintenance_record import MaintenanceRecord
from app.models.reminder import Reminder
from app.models.room import Room

REMINDER_LEAD_DAYS = 7


class ReminderGenerationService:
    """
    Scans appliance warranty dates and maintenance due dates, and pre-creates
    Reminder rows once they fall within the lead window. The delivery cron
    (see inngest_functions.deliver_reminders) is what actually notifies the
    user once a Reminder's due_date is reached.
    """

    def __init__(self, db: Session):
        self.db = db

    def generate(self, *, now: datetime | None = None) -> int:
        now = now or datetime.utcnow()
        window_start = now - timedelta(days=REMINDER_LEAD_DAYS)
        window_end = now + timedelta(days=REMINDER_LEAD_DAYS)

        created = self._generate_warranty_reminders(window_start, window_end)
        created += self._generate_maintenance_reminders(window_start, window_end)

        if created:
            self.db.commit()

        return created

    def _has_active_reminder(self, reminder_type: str, **filters) -> bool:
        query = self.db.query(Reminder).filter(
            Reminder.reminder_type == reminder_type,
            Reminder.status != "dismissed",
        )
        for field, value in filters.items():
            query = query.filter(getattr(Reminder, field) == value)
        return query.first() is not None

    def _generate_warranty_reminders(self, window_start: datetime, window_end: datetime) -> int:
        appliances = (
            self.db.query(Appliance)
            .join(Room, Appliance.room_id == Room.id)
            .join(Home, Room.home_id == Home.id)
            .filter(
                Appliance.warranty_expiration_date.isnot(None),
                Appliance.warranty_expiration_date >= window_start,
                Appliance.warranty_expiration_date <= window_end,
            )
            .all()
        )

        created = 0
        for appliance in appliances:
            if self._has_active_reminder("warranty", appliance_id=appliance.id):
                continue

            room = appliance.room
            user_id = room.home.user_id if room and room.home else None
            if user_id is None:
                continue

            due_date = appliance.warranty_expiration_date - timedelta(days=REMINDER_LEAD_DAYS)
            self.db.add(
                Reminder(
                    user_id=user_id,
                    title=f"{appliance.name} warranty expires on {appliance.warranty_expiration_date.date()}",
                    reminder_type="warranty",
                    appliance_id=appliance.id,
                    due_date=due_date,
                    status="pending",
                )
            )
            created += 1
        return created

    def _generate_maintenance_reminders(self, window_start: datetime, window_end: datetime) -> int:
        records = (
            self.db.query(MaintenanceRecord)
            .join(Appliance, MaintenanceRecord.appliance_id == Appliance.id)
            .join(Room, Appliance.room_id == Room.id)
            .join(Home, Room.home_id == Home.id)
            .filter(
                MaintenanceRecord.next_due_date.isnot(None),
                MaintenanceRecord.next_due_date >= window_start,
                MaintenanceRecord.next_due_date <= window_end,
            )
            .all()
        )

        created = 0
        for record in records:
            if self._has_active_reminder("maintenance", maintenance_record_id=record.id):
                continue

            appliance = record.appliance
            room = appliance.room if appliance else None
            user_id = room.home.user_id if room and room.home else None
            if user_id is None or appliance is None:
                continue

            due_date = record.next_due_date - timedelta(days=REMINDER_LEAD_DAYS)
            self.db.add(
                Reminder(
                    user_id=user_id,
                    title=f"{appliance.name} maintenance due: {record.maintenance_type}",
                    reminder_type="maintenance",
                    appliance_id=appliance.id,
                    maintenance_record_id=record.id,
                    due_date=due_date,
                    status="pending",
                )
            )
            created += 1
        return created
