from uuid import UUID

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.appliance import ApplianceResponse
from app.services.appliance_ai_service import ApplianceAIService

router = APIRouter(prefix="/rooms/{room_id}/appliances", tags=["Appliances"])


@router.post("/identify", response_model=ApplianceResponse, status_code=status.HTTP_201_CREATED)
def identify_appliance(
    room_id: UUID,
    photo: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ApplianceResponse:
    contents = photo.file.read()
    return ApplianceAIService(db).identify_and_create(
        contents, photo.content_type, room_id, current_user.id
    )
