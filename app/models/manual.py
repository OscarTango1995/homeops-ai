from uuid import uuid4

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Uuid,func
from sqlalchemy.orm import relationship

from app.database.base import Base


class Manual(Base):
    __tablename__ = "manuals"

    id = Column(Uuid, primary_key=True, index=True, default=uuid4)
    appliance_id = Column(Uuid, ForeignKey("appliances.id"))
    filename = Column(String, index=True)
    file_path = Column(String, index=True)
    file_size = Column(Integer, index=True)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

    appliance = relationship("Appliance", back_populates="manuals")
