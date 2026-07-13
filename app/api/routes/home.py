from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.home import HomeCreate, HomeResponse, HomeUpdate
from app.services.home_service import HomeService

router = APIRouter(
    prefix="/homes",
    tags=["Homes"],
)


@router.post("", response_model=HomeResponse, status_code=status.HTTP_201_CREATED)
def create_home(
    home_data: HomeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> HomeResponse:
    return HomeService(db).create(home_data, current_user.id)


@router.get("", response_model=list[HomeResponse])
def list_homes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[HomeResponse]:
    return HomeService(db).get_all(current_user.id)


@router.get("/{home_id}", response_model=HomeResponse)
def get_home(
    home_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> HomeResponse:
    return HomeService(db).get_by_id(home_id, current_user.id)


@router.patch("/{home_id}", response_model=HomeResponse)
def update_home(
    home_id: UUID,
    home_data: HomeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> HomeResponse:
    return HomeService(db).update(home_id, home_data, current_user.id)


@router.delete("/{home_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_home(
    home_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    HomeService(db).delete(home_id, current_user.id)
