import sqlalchemy
from sqlalchemy import Column, String, DateTime, func, ForeignKey, Integer, Date
from sqlalchemy.orm import relationship

from app.core.database import Base

class Usage(Base):
    __tablename__ = "usage"

    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    # The start date of the billing period (e.g., 2023-01-01)
    period = Column(Date, primary_key=True)

    minutes_used = Column(Integer, default=0, nullable=False)
    docs_used = Column(Integer, default=0, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="usage")
