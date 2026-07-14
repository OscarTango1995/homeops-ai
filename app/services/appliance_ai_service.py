from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ai.errors import map_ai_error
from app.ai.extraction.vision import identify_appliance_from_image
from app.config.settings import settings
from app.core.file_validation import ALLOWED_IMAGE_TYPES, validate_upload
from app.models.appliance import Appliance
from app.repositories.appliance_repository import ApplianceRepository
from app.repositories.room_repository import RoomRepository


class ApplianceAIService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = ApplianceRepository(db)
        self.room_repository = RoomRepository(db)

    def identify_and_create(
        self,
        photo_bytes: bytes,
        content_type: str | None,
        room_id: UUID,
        user_id: UUID,
    ) -> Appliance:
        room = self.room_repository.get_by_id_for_user(room_id, user_id)
        if room is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Room not found",
            )

        validate_upload(
            photo_bytes,
            content_type,
            ALLOWED_IMAGE_TYPES,
            settings.max_image_upload_mb * 1024 * 1024,
        )

        try:
            identification = identify_appliance_from_image(photo_bytes, content_type)
        except Exception as e:
            raise map_ai_error(e)

        db_appliance = Appliance(
            room_id=room_id,
            name=identification.name,
            brand=identification.brand,
            model=identification.model,
            serial_number=identification.serial_number,
            status="active",
        )
        appliance = self.repository.create(db_appliance)
        try:
            self.db.commit()
            self.db.refresh(appliance)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
        return appliance
