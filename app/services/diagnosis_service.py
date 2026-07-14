from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ai.agents.diagnosis_graph import run_diagnosis
from app.ai.errors import map_ai_error
from app.ai.agents.synthesis_agent import DiagnosisResult
from app.repositories.appliance_repository import ApplianceRepository


class DiagnosisService:
    def __init__(self, db: Session):
        self.db = db
        self.appliance_repository = ApplianceRepository(db)

    def diagnose(self, appliance_id: UUID, symptom: str, user_id: UUID) -> DiagnosisResult:
        appliance = self.appliance_repository.get_by_id_for_user(appliance_id, user_id)
        if appliance is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appliance not found",
            )

        appliance_context = appliance.name
        if appliance.brand:
            appliance_context += f", brand {appliance.brand}"
        if appliance.model:
            appliance_context += f", model {appliance.model}"

        try:
            return run_diagnosis(appliance_context, symptom, user_id, appliance_id)
        except Exception as e:
            raise map_ai_error(e)
