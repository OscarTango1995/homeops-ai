from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.manual import ManualCreate, ManualResponse, ManualUpdate
from app.services.inngest_service import InngestService
from app.services.manual_service import ManualService
from app.services.upload_utils import resolve_upload_dir as _resolve_upload_dir
from app.services.upload_utils import safe_upload_name as _safe_upload_name

appliances_router = APIRouter(prefix="/appliances/{appliance_id}/manuals", tags=["Manuals"])
manuals_router = APIRouter(prefix="/manuals", tags=["Manuals"])


@appliances_router.post("", response_model=ManualResponse, status_code=status.HTTP_201_CREATED)
def create_manual(
    appliance_id: UUID,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ManualResponse:
    upload_dir = _resolve_upload_dir()
    upload_dir.mkdir(parents=True, exist_ok=True)

    file_bytes = file.file.read()
    if not file_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty")

    safe_name = _safe_upload_name(file.filename or "manual.pdf")
    destination = upload_dir / safe_name
    destination.write_bytes(file_bytes)

    manual_data = ManualCreate(
        filename=file.filename or safe_name,
        file_path=str(destination.resolve()),
        file_size=len(file_bytes),
    )
    manual = ManualService(db).create(manual_data, appliance_id, current_user.id)
    background_tasks.add_task(
        InngestService().dispatch_manual_ingestion,
        str(manual.id),
        str(appliance_id),
        manual.file_path,
        manual.filename,
        manual.file_size,
    )
    return manual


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
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    service = ManualService(db)
    file_path = service.get_by_id(manual_id, current_user.id).file_path
    service.delete(manual_id, current_user.id)
    background_tasks.add_task(
        InngestService().dispatch_manual_deletion,
        str(manual_id),
        file_path,
    )
