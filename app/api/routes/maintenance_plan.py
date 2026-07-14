from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.ai import MaintenancePlanResponse
from app.services.maintenance_plan_service import MaintenancePlanService

router = APIRouter(
    prefix="/appliances/{appliance_id}/maintenance-records", tags=["Maintenance Records"]
)


@router.post(
    "/generate-plan", response_model=MaintenancePlanResponse, status_code=status.HTTP_201_CREATED
)
def generate_maintenance_plan(
    appliance_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MaintenancePlanResponse:
    records = MaintenancePlanService(db).generate_and_create(appliance_id, current_user.id)
    return MaintenancePlanResponse(records=records)
