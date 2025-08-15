import sqlalchemy
from sqlalchemy import Column, String, DateTime, func, ForeignKey, Integer, Enum as SQLAlchemyEnum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
import enum

from app.core.database import Base

class DocumentStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    QUEUED = "queued"
    PROCESSING = "processing"
    DONE = "done"
    ERROR = "error"

class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)

    filename = Column(String, nullable=False) # Original filename
    stored_filename = Column(String, nullable=False, unique=True) # UUID-based filename on disk
    size = Column(Integer, nullable=False) # size in bytes
    mime_type = Column(String, nullable=False)
    status = Column(SQLAlchemyEnum(DocumentStatus), default=DocumentStatus.UPLOADED, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    owner = relationship("User", back_populates="documents")
    analyses = relationship("Analysis", back_populates="document", cascade="all, delete-orphan")
