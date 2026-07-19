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

    def update(
        self,
        record_id: UUID,
        record_data: MaintenanceRecordUpdate,
        user_id: UUID,
    ) -> MaintenanceRecord:
        db_record = self.get_by_id(record_id, user_id)
        update_data = record_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_record, field, value)
        try:
            record = self.repository.update(db_record)
            self.db.commit()
            self.db.refresh(record)
            return record
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )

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
