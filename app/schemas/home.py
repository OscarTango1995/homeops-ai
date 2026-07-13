from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from uuid import UUID


class HomeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    address: str = Field(..., min_length=1, max_length=255)


class HomeCreate(HomeBase):
    pass


class HomeUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    address: str | None = Field(None, min_length=1, max_length=255)


class HomeResponse(HomeBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
