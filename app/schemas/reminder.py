from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

ReminderType = Literal["warranty", "maintenance", "custom"]
ReminderStatus = Literal["pending", "sent", "dismissed"]


class ReminderCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    reminder_type: ReminderType
    due_date: datetime
    appliance_id: UUID | None = None
    maintenance_record_id: UUID | None = None


class ReminderUpdate(BaseModel):
    status: ReminderStatus | None = None


class ReminderResponse(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    reminder_type: str
    appliance_id: UUID | None
    maintenance_record_id: UUID | None
    due_date: datetime
    status: str
    sent_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
