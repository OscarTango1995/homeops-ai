from uuid import UUID

from sqlalchemy.orm import Session

from app.models.appliance import Appliance
from app.models.home import Home
from app.models.manual import Manual
from app.models.room import Room


class ManualRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, manual: Manual) -> Manual:
        self.db.add(manual)
        self.db.flush()
        self.db.refresh(manual)
        return manual

    def get_by_id_for_user(self, manual_id: UUID, user_id: UUID) -> Manual | None:
        return (
            self.db.query(Manual)
            .join(Appliance, Manual.appliance_id == Appliance.id)
            .join(Room, Appliance.room_id == Room.id)
            .join(Home, Room.home_id == Home.id)
            .filter(Manual.id == manual_id, Home.user_id == user_id)
            .first()
        )

    def get_all_by_appliance(self, appliance_id: UUID) -> list[Manual]:
        return self.db.query(Manual).filter(Manual.appliance_id == appliance_id).all()

    def update(self, manual: Manual) -> Manual:
        self.db.flush()
        self.db.refresh(manual)
        return manual

    def delete(self, manual: Manual) -> None:
        self.db.delete(manual)
