from uuid import UUID

from sqlalchemy.orm import Session

from app.models.home import Home


class HomeRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, home: Home) -> Home:
        self.db.add(home)
        self.db.flush()
        self.db.refresh(home)
        return home

    def get_by_id(self, home_id: UUID, user_id: UUID) -> Home | None:
        return (
            self.db.query(Home)
            .filter(Home.id == home_id, Home.user_id == user_id)
            .first()
        )

    def get_all_by_user(self, user_id: UUID) -> list[Home]:
        return self.db.query(Home).filter(Home.user_id == user_id).all()

    def update(self, home: Home) -> Home:
        self.db.flush()
        self.db.refresh(home)
        return home

    def delete(self, home: Home) -> None:
        self.db.delete(home)
