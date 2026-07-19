from uuid import UUID

from sqlalchemy.orm import Session

from app.models.home import Home
from app.models.room import Room


class RoomRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, room: Room) -> Room:
        self.db.add(room)
        self.db.flush()
        self.db.refresh(room)
        return room

    def get_by_id(self, room_id: UUID, home_id: UUID) -> Room | None:
        return (
            self.db.query(Room)
            .filter(Room.id == room_id, Room.home_id == home_id)
            .first()
        )

    def get_by_id_for_user(self, room_id: UUID, user_id: UUID) -> Room | None:
        return (
            self.db.query(Room)
            .join(Home, Room.home_id == Home.id)
            .filter(Room.id == room_id, Home.user_id == user_id)
            .first()
        )

    def get_all_by_home(self, home_id: UUID) -> list[Room]:
        return self.db.query(Room).filter(Room.home_id == home_id).all()

    def update(self, room: Room) -> Room:
        self.db.flush()
        self.db.refresh(room)
        return room

    def delete(self, room: Room) -> None:
        self.db.delete(room)
