from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.ai import ManualIngestionStatusResponse
from app.schemas.manual import ManualResponse
from app.services.document_ai_service import DocumentAIService, process_manual_ingestion

appliances_router = APIRouter(prefix="/appliances/{appliance_id}/manuals", tags=["Manuals"])
manuals_router = APIRouter(prefix="/manuals", tags=["Manuals"])


@appliances_router.post("/upload", response_model=ManualResponse, status_code=status.HTTP_202_ACCEPTED)
def upload_manual(
    appliance_id: UUID,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ManualResponse:
    contents = file.file.read()
    manual = DocumentAIService(db).create_pending_upload(
        contents, file.filename or "upload", file.content_type, appliance_id, current_user.id
    )
    background_tasks.add_task(
        process_manual_ingestion,
        manual.id,
        contents,
        file.content_type,
        appliance_id,
        current_user.id,
    )
    return manual


@manuals_router.get("/{manual_id}/ingestion-status", response_model=ManualIngestionStatusResponse)
def get_manual_ingestion_status(
    manual_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ManualIngestionStatusResponse:
    manual = DocumentAIService(db).get_status(manual_id, current_user.id)
    return ManualIngestionStatusResponse(
        manual_id=manual.id,
        ingestion_status=manual.ingestion_status,
        extracted_facts=manual.extracted_facts,
    )
