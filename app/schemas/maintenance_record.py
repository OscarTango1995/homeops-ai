from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class MaintenanceRecordBase(BaseModel):
    maintenance_type: str = Field(..., min_length=1, max_length=100)
    description: str | None = None
    cost: Decimal | None = Field(None, max_digits=10, decimal_places=2)
    performed_at: datetime | None = None
    next_due_date: datetime | None = None
    interval_days: int | None = Field(
        None, description="Recurrence interval in days, if this task repeats on a known schedule"
    )


class MaintenanceRecordCreate(MaintenanceRecordBase):
    pass


class MaintenanceRecordUpdate(BaseModel):
    maintenance_type: str | None = Field(None, min_length=1, max_length=100)
    description: str | None = None
    cost: Decimal | None = Field(None, max_digits=10, decimal_places=2)
    performed_at: datetime | None = None
    next_due_date: datetime | None = None
    interval_days: int | None = None


class MaintenanceRecordResponse(MaintenanceRecordBase):
    id: UUID
    appliance_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
