from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.home import Home
from app.repositories.home_repository import HomeRepository
from app.schemas.home import HomeCreate, HomeUpdate


class HomeService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = HomeRepository(db)

    def create(self, home_data: HomeCreate, user_id: UUID) -> Home:
        db_home = Home(
            user_id=user_id,
            name=home_data.name,
            address=home_data.address,
        )
        home = self.repository.create(db_home)
        try:
            self.db.commit()
            self.db.refresh(home)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
        return home

    def get_by_id(self, home_id: UUID, user_id: UUID) -> Home:
        home = self.repository.get_by_id(home_id, user_id)
        if home is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Home not found",
            )
        return home

    def get_all(self, user_id: UUID) -> list[Home]:
        return self.repository.get_all_by_user(user_id)

    def update(
        self, home_id: UUID, home_data: HomeUpdate, user_id: UUID
    ) -> Home:
        db_home = self.get_by_id(home_id, user_id)
        update_data = home_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_home, field, value)
        try:
            home = self.repository.update(db_home)
            self.db.commit()
            self.db.refresh(home)
            return home
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )

    def delete(self, home_id: UUID, user_id: UUID) -> None:
        home = self.get_by_id(home_id, user_id)
        try:
            self.repository.delete(home)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
