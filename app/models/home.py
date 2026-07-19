from uuid import uuid4

from sqlalchemy import Column, DateTime, ForeignKey, String, Uuid,func
from sqlalchemy.orm import relationship

from app.database.base import Base


class Home(Base):
    __tablename__ = "homes"

    id = Column(Uuid, primary_key=True, index=True, default=uuid4)
    user_id = Column(Uuid, ForeignKey("users.id"))
    name = Column(String, index=True)
    address = Column(String, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="homes")
    rooms = relationship("Room", back_populates="home", cascade="all, delete-orphan")
