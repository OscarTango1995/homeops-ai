from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.appliance import Appliance
from app.repositories.appliance_repository import ApplianceRepository
from app.repositories.room_repository import RoomRepository
from app.schemas.appliance import ApplianceCreate, ApplianceUpdate
from app.ai.appliance.models import ApplianceLookup

class ApplianceService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = ApplianceRepository(db)
        self.room_repository = RoomRepository(db)

    def _get_owned_room(self, room_id: UUID, user_id: UUID):
        room = self.room_repository.get_by_id_for_user(room_id, user_id)
        if room is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Room not found",
            )
        return room

    def create(
        self, appliance_data: ApplianceCreate, room_id: UUID, user_id: UUID
    ) -> Appliance:
        self._get_owned_room(room_id, user_id)
        db_appliance = Appliance(room_id=room_id, **appliance_data.model_dump())
        appliance = self.repository.create(db_appliance)
        try:
            self.db.commit()
            self.db.refresh(appliance)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
        return appliance

    def get_by_id(self, appliance_id: UUID, user_id: UUID) -> Appliance:
        appliance = self.repository.get_by_id_for_user(appliance_id, user_id)
        if appliance is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appliance not found",
            )
        return appliance

    def get_all(self, room_id: UUID, user_id: UUID) -> list[Appliance]:
        self._get_owned_room(room_id, user_id)
        return self.repository.get_all_by_room(room_id)

    def update(
        self, appliance_id: UUID, appliance_data: ApplianceUpdate, user_id: UUID
    ) -> Appliance:
        db_appliance = self.get_by_id(appliance_id, user_id)
        update_data = appliance_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_appliance, field, value)
        try:
            appliance = self.repository.update(db_appliance)
            self.db.commit()
            self.db.refresh(appliance)
            return appliance
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )

    def delete(self, appliance_id: UUID, user_id: UUID) -> None:
        appliance = self.get_by_id(appliance_id, user_id)
        try:
            self.repository.delete(appliance)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )

    def find_matching(
        self,
        user_id: UUID,
        lookup: ApplianceLookup,
    ) -> list[Appliance]:
    
        return self.repository.find_matching(
            user_id=user_id,
            lookup=lookup,
        )