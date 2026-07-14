from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.manual import Manual
from app.repositories.appliance_repository import ApplianceRepository
from app.repositories.manual_repository import ManualRepository
from app.schemas.manual import ManualCreate, ManualUpdate


class ManualService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = ManualRepository(db)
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
        self, manual_data: ManualCreate, appliance_id: UUID, user_id: UUID
    ) -> Manual:
        self._get_owned_appliance(appliance_id, user_id)
        db_manual = Manual(
            appliance_id=appliance_id,
            ingestion_status="complete",  # no AI ingestion runs for manually-entered metadata
            **manual_data.model_dump(),
        )
        manual = self.repository.create(db_manual)
        try:
            self.db.commit()
            self.db.refresh(manual)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
        return manual

    def get_by_id(self, manual_id: UUID, user_id: UUID) -> Manual:
        manual = self.repository.get_by_id_for_user(manual_id, user_id)
        if manual is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Manual not found",
            )
        return manual

    def get_all(self, appliance_id: UUID, user_id: UUID) -> list[Manual]:
        self._get_owned_appliance(appliance_id, user_id)
        return self.repository.get_all_by_appliance(appliance_id)

    def update(self, manual_id: UUID, manual_data: ManualUpdate, user_id: UUID) -> Manual:
        db_manual = self.get_by_id(manual_id, user_id)
        update_data = manual_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_manual, field, value)
        try:
            manual = self.repository.update(db_manual)
            self.db.commit()
            self.db.refresh(manual)
            return manual
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )

    def delete(self, manual_id: UUID, user_id: UUID) -> None:
        manual = self.get_by_id(manual_id, user_id)
        try:
            self.repository.delete(manual)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
