from datetime import date
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ai.errors import map_ai_error
from app.ai.extraction.planning import generate_maintenance_plan
from app.models.maintenance_record import MaintenanceRecord
from app.repositories.appliance_repository import ApplianceRepository
from app.schemas.maintenance_record import MaintenanceRecordCreate
from app.services.maintenance_record_service import MaintenanceRecordService


class MaintenancePlanService:
    def __init__(self, db: Session):
        self.db = db
        self.appliance_repository = ApplianceRepository(db)

    def generate_and_create(
        self, appliance_id: UUID, user_id: UUID
    ) -> list[MaintenanceRecord]:
        appliance = self.appliance_repository.get_by_id_for_user(appliance_id, user_id)
        if appliance is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appliance not found",
            )

        try:
            plan = generate_maintenance_plan(
                name=appliance.name,
                brand=appliance.brand,
                model=appliance.model,
                installation_date=(
                    appliance.installation_date.date().isoformat()
                    if appliance.installation_date
                    else None
                ),
                notes=appliance.notes,
            )
        except Exception as e:
            raise map_ai_error(e)

        record_service = MaintenanceRecordService(self.db)
        created_records = []
        for task in plan.tasks:
            try:
                date.fromisoformat(task.next_due_date)
            except ValueError:
                continue
            record_data = MaintenanceRecordCreate(
                maintenance_type=task.maintenance_type,
                description=task.description,
                next_due_date=task.next_due_date,
            )
            record = record_service.create(record_data, appliance_id, user_id)
            created_records.append(record)
        return created_records
