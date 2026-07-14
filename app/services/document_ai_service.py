from datetime import date, datetime
from uuid import UUID, uuid4

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.core.file_validation import ALLOWED_DOCUMENT_TYPES, validate_upload
from app.core.storage import delete_upload, save_upload_bytes
from app.database.session import SessionLocal
from app.models.appliance import Appliance
from app.models.manual import Manual
from app.repositories.appliance_repository import ApplianceRepository
from app.repositories.manual_repository import ManualRepository
from app.services.manual_ingestion_service import ingest_and_extract


def _safe_parse_date(value: str | None) -> date | None:
    if value is None:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


class DocumentAIService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = ManualRepository(db)
        self.appliance_repository = ApplianceRepository(db)

    def create_pending_upload(
        self,
        contents: bytes,
        filename: str,
        content_type: str | None,
        appliance_id: UUID,
        user_id: UUID,
    ) -> Manual:
        """Validates and saves the upload, creates a 'pending' Manual row, and
        returns immediately. The actual parse/chunk/embed/extract work happens
        later in process_manual_ingestion, run as a background task so the
        request doesn't block on it.
        """
        appliance = self.appliance_repository.get_by_id_for_user(appliance_id, user_id)
        if appliance is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appliance not found",
            )

        validate_upload(
            contents,
            content_type,
            ALLOWED_DOCUMENT_TYPES,
            settings.max_document_upload_mb * 1024 * 1024,
        )

        file_path, file_size = save_upload_bytes(contents, filename, subdir="manuals")

        db_manual = Manual(
            id=uuid4(),
            appliance_id=appliance_id,
            filename=filename,
            file_path=file_path,
            file_size=file_size,
            ingestion_status="pending",
        )
        manual = self.repository.create(db_manual)
        try:
            self.db.commit()
            self.db.refresh(manual)
        except Exception as e:
            self.db.rollback()
            delete_upload(file_path)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
            )
        return manual

    def get_status(self, manual_id: UUID, user_id: UUID) -> Manual:
        manual = self.repository.get_by_id_for_user(manual_id, user_id)
        if manual is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Manual not found",
            )
        return manual


def process_manual_ingestion(
    manual_id: UUID,
    contents: bytes,
    content_type: str,
    appliance_id: UUID,
    user_id: UUID,
) -> None:
    """Runs as a FastAPI BackgroundTask, after the HTTP response has already
    been sent -- the request-scoped DB session is closed by then, so this opens
    its own.
    """
    db = SessionLocal()
    try:
        manual = db.query(Manual).filter(Manual.id == manual_id).first()
        if manual is None:
            return
        manual.ingestion_status = "processing"
        db.commit()

        try:
            extraction = ingest_and_extract(contents, content_type, user_id, appliance_id, manual_id)
        except Exception as e:
            manual.ingestion_status = "failed"
            manual.extracted_facts = {"error": str(e)}
            db.commit()
            return

        appliance = db.query(Appliance).filter(Appliance.id == appliance_id).first()
        fields_updated: list[str] = []
        purchase_date = _safe_parse_date(extraction.purchase_date)
        if purchase_date and appliance and appliance.purchase_date is None:
            appliance.purchase_date = datetime.combine(purchase_date, datetime.min.time())
            fields_updated.append("purchase_date")
        warranty_date = _safe_parse_date(extraction.warranty_expiration_date)
        if warranty_date and appliance and appliance.warranty_expiration_date is None:
            appliance.warranty_expiration_date = datetime.combine(
                warranty_date, datetime.min.time()
            )
            fields_updated.append("warranty_expiration_date")

        manual.ingestion_status = "complete"
        manual.extracted_facts = {
            "document_type": extraction.document_type,
            "summary": extraction.summary,
            "brand": extraction.brand,
            "model_number": extraction.model_number,
            "purchase_date": extraction.purchase_date,
            "warranty_expiration_date": extraction.warranty_expiration_date,
            "appliance_fields_updated": fields_updated,
        }
        db.commit()
    finally:
        db.close()
