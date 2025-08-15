import sqlalchemy
from sqlalchemy import Column, String, DateTime, func, Enum as SQLAlchemyEnum
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base

class Plan(str, enum.Enum):
    FREE = "free"
    PRO = "pro"

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)  # Clerk User ID
    email = Column(String, unique=True, index=True, nullable=False)
    plan = Column(SQLAlchemyEnum(Plan), default=Plan.FREE, nullable=False)
    stripe_customer_id = Column(String, unique=True, index=True, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    documents = relationship("Document", back_populates="owner")
    usage = relationship("Usage", back_populates="user", uselist=False)
