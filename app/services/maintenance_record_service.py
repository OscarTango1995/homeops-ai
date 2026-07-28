from datetime import timedelta
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.maintenance_record import MaintenanceRecord
from app.repositories.appliance_repository import ApplianceRepository
from app.repositories.maintenance_record_repository import MaintenanceRecordRepository
from app.schemas.maintenance_record import (
    MaintenanceRecordCreate,
    MaintenanceRecordUpdate,
)

# Applied when a completed task has no known interval (e.g. it was scheduled
# manually rather than extracted from a manual). Keeps every completed task
# recurring rather than only ones with a specific interval on record.
DEFAULT_RECURRENCE_INTERVAL_DAYS = 90


class MaintenanceRecordService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = MaintenanceRecordRepository(db)
        self.appliance_repository = ApplianceRepository(db)

    def _get_owned_appliance(self, appliance_id: UUID, user_id: UUID):
        appliance = self.appliance_repository.get_by_id_for_user(appliance_id, user_id)
        if appliance is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appliance not found",
            )
        return appliance

    def create(
        self,
        record_data: MaintenanceRecordCreate,
        appliance_id: UUID,
        user_id: UUID,
    ) -> MaintenanceRecord:
        self._get_owned_appliance(appliance_id, user_id)
        db_record = MaintenanceRecord(
            appliance_id=appliance_id, **record_data.model_dump()
        )
        record = self.repository.create(db_record)
        try:
            self.db.commit()
            self.db.refresh(record)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
        return record

    def get_by_id(self, record_id: UUID, user_id: UUID) -> MaintenanceRecord:
        record = self.repository.get_by_id_for_user(record_id, user_id)
        if record is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Maintenance record not found",
            )
        return record

    def get_all(self, appliance_id: UUID, user_id: UUID) -> list[MaintenanceRecord]:
        self._get_owned_appliance(appliance_id, user_id)
        return self.repository.get_all_by_appliance(appliance_id)

    def get_all_for_user(self, user_id: UUID) -> list[MaintenanceRecord]:
        return self.repository.get_all_for_user(user_id)

    def update(
        self,
        record_id: UUID,
        record_data: MaintenanceRecordUpdate,
        user_id: UUID,
    ) -> MaintenanceRecord:
        db_record = self.get_by_id(record_id, user_id)
        was_incomplete = db_record.performed_at is None
        update_data = record_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_record, field, value)
        try:
            record = self.repository.update(db_record)
            self.db.commit()
            self.db.refresh(record)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )

        # A task just transitioned to completed: schedule its next occurrence
        # so it goes back into the upcoming-maintenance window automatically.
        # Uses the task's own known interval if it has one (from the manual
        # or research it was extracted from), otherwise falls back to a
        # default cadence — every completed task recurs, not just ones with
        # a specific interval on record.
        if was_incomplete and record.performed_at:
            record.next_occurrence = self._schedule_next_occurrence(record)
        else:
            record.next_occurrence = None

        return record

    def _schedule_next_occurrence(self, record: MaintenanceRecord) -> MaintenanceRecord:
        interval_days = record.interval_days or DEFAULT_RECURRENCE_INTERVAL_DAYS
        next_record = MaintenanceRecord(
            appliance_id=record.appliance_id,
            maintenance_type=record.maintenance_type,
            description=record.description,
            interval_days=interval_days,
            next_due_date=record.performed_at + timedelta(days=interval_days),
        )
        created = self.repository.create(next_record)
        try:
            self.db.commit()
            self.db.refresh(created)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
        return created

    def delete(self, record_id: UUID, user_id: UUID) -> None:
        record = self.get_by_id(record_id, user_id)
        try:
            self.repository.delete(record)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
