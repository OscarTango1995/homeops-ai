from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.maintenance_record import (
    MaintenanceRecordCreate,
    MaintenanceRecordResponse,
    MaintenanceRecordUpdate,
)
from app.services.maintenance_record_service import MaintenanceRecordService

appliances_router = APIRouter(
    prefix="/appliances/{appliance_id}/maintenance-records", tags=["Maintenance Records"]
)
records_router = APIRouter(prefix="/maintenance-records", tags=["Maintenance Records"])


@appliances_router.post(
    "", response_model=MaintenanceRecordResponse, status_code=status.HTTP_201_CREATED
)
def create_maintenance_record(
    appliance_id: UUID,
    record_data: MaintenanceRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MaintenanceRecordResponse:
    return MaintenanceRecordService(db).create(record_data, appliance_id, current_user.id)


@appliances_router.get("", response_model=list[MaintenanceRecordResponse])
def list_maintenance_records(
    appliance_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[MaintenanceRecordResponse]:
    return MaintenanceRecordService(db).get_all(appliance_id, current_user.id)


@records_router.get("/{record_id}", response_model=MaintenanceRecordResponse)
def get_maintenance_record(
    record_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MaintenanceRecordResponse:
    return MaintenanceRecordService(db).get_by_id(record_id, current_user.id)


@records_router.patch("/{record_id}", response_model=MaintenanceRecordResponse)
def update_maintenance_record(
    record_id: UUID,
    record_data: MaintenanceRecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MaintenanceRecordResponse:
    return MaintenanceRecordService(db).update(record_id, record_data, current_user.id)


@records_router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_maintenance_record(
    record_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    MaintenanceRecordService(db).delete(record_id, current_user.id)
