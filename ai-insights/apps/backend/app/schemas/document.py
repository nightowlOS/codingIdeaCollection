import uuid
from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional

from app.models.document import DocumentStatus as DocumentStatusEnum
from app.models.analysis import AnalysisKind as AnalysisKindEnum

# Base schema for common document attributes
class DocumentBase(BaseModel):
    filename: str
    size: int
    mime_type: str

# Schema for creating a document in the database
class DocumentCreate(DocumentBase):
    user_id: str
    stored_filename: str

# Schema for reading a document from the database
class Document(DocumentBase):
    id: uuid.UUID
    status: DocumentStatusEnum
    created_at: datetime

    class Config:
        orm_mode = True # Pydantic v1 compatibility. In Pydantic v2, it's `from_attributes = True`
        from_attributes = True


# Schema for the analysis request body
class AnalysisRequest(BaseModel):
    tasks: List[AnalysisKindEnum] = Field(..., min_items=1)


# Schema for a single analysis result
class AnalysisResult(BaseModel):
    kind: AnalysisKindEnum
    payload: dict | list
    created_at: datetime

    class Config:
        orm_mode = True
        from_attributes = True


# Schema for the document status response
class DocumentStatusResponse(BaseModel):
    id: uuid.UUID
    status: DocumentStatusEnum
    analyses: Optional[List[AnalysisResult]] = []

    class Config:
        orm_mode = True
        from_attributes = True
