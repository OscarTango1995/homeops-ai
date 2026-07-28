from uuid import uuid4

from sqlalchemy import Column, DateTime, ForeignKey, String, Uuid, func
from sqlalchemy.orm import relationship

from app.database.base import Base


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Uuid, primary_key=True, index=True, default=uuid4)
    user_id = Column(Uuid, ForeignKey("users.id"), index=True)
    title = Column(String, index=True)
    reminder_type = Column(String, index=True)  # warranty | maintenance | custom
    appliance_id = Column(Uuid, ForeignKey("appliances.id"), nullable=True)
    maintenance_record_id = Column(Uuid, ForeignKey("maintenance_records.id"), nullable=True)
    due_date = Column(DateTime, index=True)
    status = Column(String, index=True, default="pending")  # pending | sent | dismissed
    sent_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="reminders")
    appliance = relationship("Appliance", back_populates="reminders")
    maintenance_record = relationship("MaintenanceRecord", back_populates="reminders")
