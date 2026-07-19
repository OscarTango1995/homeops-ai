from uuid import UUID

from sqlalchemy.orm import Session
from app.models.appliance import Appliance
from app.models.home import Home
from app.models.room import Room
from sqlalchemy import or_
from sqlalchemy import and_
from app.ai.appliance.models import ApplianceLookup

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

    def find_by_brand_and_type(
        self,
        user_id: UUID,
        brand: str,
        appliance_type: str,
    ) -> list[Appliance]:
        return (
            self.db.query(Appliance)
            .join(Room, Appliance.room_id == Room.id)
            .join(Home, Room.home_id == Home.id)
            .filter(
                Home.user_id == user_id,
                Appliance.brand.ilike(f"%{brand}%"),
                Appliance.appliance_type.ilike(f"%{appliance_type}%"),
            )
            .all()
        )

    def find_by_model(
        self,
        user_id: UUID,
        model: str,
    ) -> list[Appliance]:
        return (
            self.db.query(Appliance)
            .join(Room, Appliance.room_id == Room.id)
            .join(Home, Room.home_id == Home.id)
            .filter(
                Home.user_id == user_id,
                Appliance.model.ilike(f"%{model}%"),
            )
            .all()
        )

    def get_all_for_user(
        self,
        user_id: UUID,
    ) -> list[Appliance]:
        return (
            self.db.query(Appliance)
            .join(Room, Appliance.room_id == Room.id)
            .join(Home, Room.home_id == Home.id)
            .filter(Home.user_id == user_id)
            .all()
        )    

    def find_matching(
        self,
        user_id: UUID,
        lookup: ApplianceLookup,
    ) -> list[Appliance]:

        query = (
            self.db.query(Appliance)
            .join(Room, Appliance.room_id == Room.id)
            .join(Home, Room.home_id == Home.id)
            .filter(Home.user_id == user_id)
        )

        if lookup.brand:
            query = query.filter(
                Appliance.brand.ilike(f"%{lookup.brand}%")
            )

        if lookup.model:
            query = query.filter(
                Appliance.model.ilike(f"%{lookup.model}%")
            )

        if lookup.appliance_type:
            query = query.filter(
                Appliance.appliance_type.ilike(
                    f"%{lookup.appliance_type}%"
                )
            )

        if lookup.room:
            query = query.filter(
                Room.name.ilike(f"%{lookup.room}%")
            )

        if lookup.appliance_name:
            query = query.filter(
                Appliance.name.ilike(
                    f"%{lookup.appliance_name}%"
                )
            )

        return query.all()