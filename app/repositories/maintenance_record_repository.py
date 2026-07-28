from uuid import UUID

from sqlalchemy.orm import Session

from app.models.appliance import Appliance
from app.models.home import Home
from app.models.maintenance_record import MaintenanceRecord
from app.models.room import Room


class MaintenanceRecordRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, record: MaintenanceRecord) -> MaintenanceRecord:
        self.db.add(record)
        self.db.flush()
        self.db.refresh(record)
        return record

    def get_by_id_for_user(
        self, record_id: UUID, user_id: UUID
    ) -> MaintenanceRecord | None:
        return (
            self.db.query(MaintenanceRecord)
            .join(Appliance, MaintenanceRecord.appliance_id == Appliance.id)
            .join(Room, Appliance.room_id == Room.id)
            .join(Home, Room.home_id == Home.id)
            .filter(MaintenanceRecord.id == record_id, Home.user_id == user_id)
            .first()
        )

    def get_all_by_appliance(self, appliance_id: UUID) -> list[MaintenanceRecord]:
        return (
            self.db.query(MaintenanceRecord)
            .filter(MaintenanceRecord.appliance_id == appliance_id)
            .all()
        )

    def get_all_for_user(self, user_id: UUID) -> list[MaintenanceRecord]:
        return (
            self.db.query(MaintenanceRecord)
            .join(Appliance, MaintenanceRecord.appliance_id == Appliance.id)
            .join(Room, Appliance.room_id == Room.id)
            .join(Home, Room.home_id == Home.id)
            .filter(Home.user_id == user_id)
            .all()
        )

    def update(self, record: MaintenanceRecord) -> MaintenanceRecord:
        self.db.flush()
        self.db.refresh(record)
        return record

    def delete(self, record: MaintenanceRecord) -> None:
        self.db.delete(record)
