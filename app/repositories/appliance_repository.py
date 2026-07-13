from uuid import UUID

from sqlalchemy.orm import Session

from app.models.appliance import Appliance
from app.models.home import Home
from app.models.room import Room


class ApplianceRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, appliance: Appliance) -> Appliance:
        self.db.add(appliance)
        self.db.flush()
        self.db.refresh(appliance)
        return appliance

    def get_by_id(self, appliance_id: UUID, room_id: UUID) -> Appliance | None:
        return (
            self.db.query(Appliance)
            .filter(Appliance.id == appliance_id, Appliance.room_id == room_id)
            .first()
        )

    def get_by_id_for_user(self, appliance_id: UUID, user_id: UUID) -> Appliance | None:
        return (
            self.db.query(Appliance)
            .join(Room, Appliance.room_id == Room.id)
            .join(Home, Room.home_id == Home.id)
            .filter(Appliance.id == appliance_id, Home.user_id == user_id)
            .first()
        )

    def get_all_by_room(self, room_id: UUID) -> list[Appliance]:
        return self.db.query(Appliance).filter(Appliance.room_id == room_id).all()

    def update(self, appliance: Appliance) -> Appliance:
        self.db.flush()
        self.db.refresh(appliance)
        return appliance

    def delete(self, appliance: Appliance) -> None:
        self.db.delete(appliance)
