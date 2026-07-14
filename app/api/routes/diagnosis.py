from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.ai import DiagnosisRequest, DiagnosisResponse
from app.services.diagnosis_service import DiagnosisService

router = APIRouter(prefix="/appliances/{appliance_id}", tags=["Diagnosis"])


@router.post("/diagnose", response_model=DiagnosisResponse, status_code=status.HTTP_200_OK)
def diagnose_appliance(
    appliance_id: UUID,
    request: DiagnosisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DiagnosisResponse:
    result = DiagnosisService(db).diagnose(
        appliance_id, request.symptom_description, current_user.id
    )
    return DiagnosisResponse(**result.model_dump())
