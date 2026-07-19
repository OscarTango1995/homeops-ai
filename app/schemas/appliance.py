from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ApplianceBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    brand: str | None = Field(None, max_length=100)
    model: str | None = Field(None, max_length=100)
    serial_number: str | None = Field(None, max_length=100)
    purchase_date: datetime | None = None
    installation_date: datetime | None = None
    warranty_expiration_date: datetime | None = None
    status: str | None = Field(None, max_length=50)
    notes: str | None = None
    appliance_type: str | None = Field(None, max_length=50)


class ApplianceCreate(ApplianceBase):
    pass


class ApplianceUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    brand: str | None = Field(None, max_length=100)
    model: str | None = Field(None, max_length=100)
    serial_number: str | None = Field(None, max_length=100)
    purchase_date: datetime | None = None
    installation_date: datetime | None = None
    warranty_expiration_date: datetime | None = None
    status: str | None = Field(None, max_length=50)
    notes: str | None = None
    appliance_type: str | None = Field(None, max_length=50)


class ApplianceResponse(ApplianceBase):
    id: UUID
    room_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
