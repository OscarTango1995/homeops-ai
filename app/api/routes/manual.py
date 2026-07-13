from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.manual import ManualCreate, ManualResponse, ManualUpdate
from app.services.manual_service import ManualService

appliances_router = APIRouter(prefix="/appliances/{appliance_id}/manuals", tags=["Manuals"])
manuals_router = APIRouter(prefix="/manuals", tags=["Manuals"])


@appliances_router.post("", response_model=ManualResponse, status_code=status.HTTP_201_CREATED)
def create_manual(
    appliance_id: UUID,
    manual_data: ManualCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ManualResponse:
    return ManualService(db).create(manual_data, appliance_id, current_user.id)


@appliances_router.get("", response_model=list[ManualResponse])
def list_manuals(
    appliance_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ManualResponse]:
    return ManualService(db).get_all(appliance_id, current_user.id)


@manuals_router.get("/{manual_id}", response_model=ManualResponse)
def get_manual(
    manual_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ManualResponse:
    return ManualService(db).get_by_id(manual_id, current_user.id)


@manuals_router.patch("/{manual_id}", response_model=ManualResponse)
def update_manual(
    manual_id: UUID,
    manual_data: ManualUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ManualResponse:
    return ManualService(db).update(manual_id, manual_data, current_user.id)


@manuals_router.delete("/{manual_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_manual(
    manual_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    ManualService(db).delete(manual_id, current_user.id)
