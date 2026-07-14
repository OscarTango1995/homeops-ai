from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ManualBase(BaseModel):
    filename: str = Field(..., min_length=1, max_length=255)
    file_path: str = Field(..., min_length=1, max_length=500)
    file_size: int = Field(..., ge=0)


class ManualCreate(ManualBase):
    pass


class ManualUpdate(BaseModel):
    filename: str | None = Field(None, min_length=1, max_length=255)


class ManualResponse(ManualBase):
    id: UUID
    appliance_id: UUID
    uploaded_at: datetime
    ingestion_status: str

    model_config = ConfigDict(from_attributes=True)
