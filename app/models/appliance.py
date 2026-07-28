from uuid import uuid4
from sqlalchemy import Column, DateTime, ForeignKey, String, Uuid,func
from sqlalchemy.orm import relationship
from app.database.base import Base


class Appliance(Base):
    __tablename__ = "appliances"

    id = Column(Uuid, primary_key=True, index=True, default=uuid4)
    name = Column(String, index=True)
    room_id = Column(Uuid, ForeignKey("rooms.id"))
    brand = Column(String, index=True)
    model = Column(String, index=True)
    serial_number = Column(String, index=True)
    purchase_date = Column(DateTime, index=True)
    installation_date = Column(DateTime, index=True)
    warranty_expiration_date = Column(DateTime, index=True)
    status = Column(String, index=True)
    notes = Column(String, index=True)
    appliance_type = Column(String, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    room = relationship("Room", back_populates="appliances")
    maintenance_records = relationship(
        "MaintenanceRecord",
        back_populates="appliance",
        cascade="all, delete-orphan",
    )
    manuals = relationship(
        "Manual",
        back_populates="appliance",
        cascade="all, delete-orphan",
    )
    reminders = relationship(
        "Reminder",
        back_populates="appliance",
        cascade="all, delete-orphan",
    )
