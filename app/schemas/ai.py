from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.maintenance_record import MaintenanceRecordResponse


class MaintenancePlanResponse(BaseModel):
    records: list[MaintenanceRecordResponse]


class ManualIngestionStatusResponse(BaseModel):
    manual_id: UUID
    ingestion_status: Literal["pending", "processing", "complete", "failed"]
    extracted_facts: dict | None


class DiagnosisRequest(BaseModel):
    symptom_description: str = Field(..., min_length=5, max_length=2000)


class DiagnosisResponse(BaseModel):
    likely_causes: list[str]
    recommended_next_steps: list[str]
    urgency: Literal["low", "medium", "high", "emergency"]
    summary: str
