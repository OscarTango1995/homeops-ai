from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.appliance import ApplianceCreate, ApplianceResponse, ApplianceUpdate
from app.services.appliance_service import ApplianceService

rooms_router = APIRouter(prefix="/rooms/{room_id}/appliances", tags=["Appliances"])
appliances_router = APIRouter(prefix="/appliances", tags=["Appliances"])


@rooms_router.post("", response_model=ApplianceResponse, status_code=status.HTTP_201_CREATED)
def create_appliance(
    room_id: UUID,
    appliance_data: ApplianceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ApplianceResponse:
    return ApplianceService(db).create(appliance_data, room_id, current_user.id)


@rooms_router.get("", response_model=list[ApplianceResponse])
def list_appliances(
    room_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ApplianceResponse]:
    return ApplianceService(db).get_all(room_id, current_user.id)


@appliances_router.get("/{appliance_id}", response_model=ApplianceResponse)
def get_appliance(
    appliance_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ApplianceResponse:
    return ApplianceService(db).get_by_id(appliance_id, current_user.id)


@appliances_router.patch("/{appliance_id}", response_model=ApplianceResponse)
def update_appliance(
    appliance_id: UUID,
    appliance_data: ApplianceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ApplianceResponse:
    return ApplianceService(db).update(appliance_id, appliance_data, current_user.id)


@appliances_router.delete("/{appliance_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_appliance(
    appliance_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    ApplianceService(db).delete(appliance_id, current_user.id)
