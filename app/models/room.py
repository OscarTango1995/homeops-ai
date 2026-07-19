from uuid import uuid4

from sqlalchemy import Column, DateTime, ForeignKey, String, Uuid,func
from sqlalchemy.orm import relationship

from app.database.base import Base


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Uuid, primary_key=True, index=True, default=uuid4)
    name = Column(String, index=True)
    home_id = Column(Uuid, ForeignKey("homes.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    home = relationship("Home", back_populates="rooms")
    appliances = relationship("Appliance", back_populates="room", cascade="all, delete-orphan")
