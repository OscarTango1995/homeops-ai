from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.room import Room
from app.repositories.home_repository import HomeRepository
from app.repositories.room_repository import RoomRepository
from app.schemas.room import RoomCreate, RoomUpdate


class RoomService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = RoomRepository(db)
        self.home_repository = HomeRepository(db)

    def _get_owned_home(self, home_id: UUID, user_id: UUID):
        home = self.home_repository.get_by_id(home_id, user_id)
        if home is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Home not found",
            )
        return home

    def create(self, room_data: RoomCreate, home_id: UUID, user_id: UUID) -> Room:
        self._get_owned_home(home_id, user_id)
        db_room = Room(home_id=home_id, name=room_data.name)
        room = self.repository.create(db_room)
        try:
            self.db.commit()
            self.db.refresh(room)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
        return room

    def get_by_id(self, room_id: UUID, user_id: UUID) -> Room:
        room = self.repository.get_by_id_for_user(room_id, user_id)
        if room is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Room not found",
            )
        return room

    def get_all(self, home_id: UUID, user_id: UUID) -> list[Room]:
        self._get_owned_home(home_id, user_id)
        return self.repository.get_all_by_home(home_id)

    def update(self, room_id: UUID, room_data: RoomUpdate, user_id: UUID) -> Room:
        db_room = self.get_by_id(room_id, user_id)
        update_data = room_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_room, field, value)
        try:
            room = self.repository.update(db_room)
            self.db.commit()
            self.db.refresh(room)
            return room
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )

    def delete(self, room_id: UUID, user_id: UUID) -> None:
        room = self.get_by_id(room_id, user_id)
        try:
            self.repository.delete(room)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
