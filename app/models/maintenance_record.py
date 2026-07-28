from uuid import uuid4

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, Uuid,func
from sqlalchemy.orm import relationship

from app.database.base import Base


class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"

    id = Column(Uuid, primary_key=True, index=True, default=uuid4)
    appliance_id = Column(Uuid, ForeignKey("appliances.id"))
    maintenance_type = Column(String, index=True)
    description = Column(String)
    cost = Column(Numeric(10, 2))
    performed_at = Column(DateTime, index=True)
    next_due_date = Column(DateTime, index=True)
    interval_days = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    appliance = relationship("Appliance", back_populates="maintenance_records")
    reminders = relationship("Reminder", back_populates="maintenance_record", cascade="all, delete-orphan")
