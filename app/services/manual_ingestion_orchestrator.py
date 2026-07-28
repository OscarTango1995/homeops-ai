from app.database.session import SessionLocal
from app.services.maintenance_schedule_service import MaintenanceScheduleService
from app.services.manual_knowledge_service import ManualKnowledgeService


def ingest_manual_with_maintenance(*, manual_id: str, appliance_id: str, file_path: str) -> dict:
    """
    Runs manual ingestion (chunk + embed) and, best-effort, extracts any
    recurring maintenance schedule the manual describes into MaintenanceRecord
    rows — falling back to general web research (see
    MaintenanceScheduleService) when the manual has no usable text or
    describes no schedule at all. A failure in the maintenance step never
    fails ingestion itself — the manual is still searchable even if schedule
    extraction breaks.
    """

    knowledge_service = ManualKnowledgeService()
    chunk_count = knowledge_service.ingest_manual(
        manual_id=manual_id, appliance_id=appliance_id, file_path=file_path
    )

    maintenance_created = 0
    db = SessionLocal()
    try:
        text = knowledge_service.extract_text(file_path)
        maintenance_created = MaintenanceScheduleService(db).extract_and_create(
            appliance_id=appliance_id, manual_text=text
        )
    except Exception as exc:
        print(f"Maintenance schedule extraction failed for manual {manual_id}: {exc}")
    finally:
        db.close()

    return {"chunks": chunk_count, "maintenance_created": maintenance_created}
