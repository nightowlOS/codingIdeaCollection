import sqlalchemy
from sqlalchemy import Column, String, DateTime, func, ForeignKey, Enum as SQLAlchemyEnum
from sqlalchemy.orm import relationship
from sqlalchemy import JSON
from sqlalchemy.dialects.postgresql import UUID
import uuid
import enum

from app.core.database import Base

class AnalysisKind(str, enum.Enum):
    SUMMARY = "summary"
    SENTIMENT = "sentiment"
    KEYWORDS = "keywords"

class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False, index=True)

    kind = Column(SQLAlchemyEnum(AnalysisKind), nullable=False)
    payload = Column(JSON, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    document = relationship("Document", back_populates="analyses")
