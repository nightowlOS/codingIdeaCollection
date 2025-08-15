import uuid
from typing import Optional
from sqlalchemy.orm import Session
from app.models.document import Document, DocumentStatus
from app.schemas.document import DocumentCreate

class CRUDDocument:
    def get(self, db: Session, id: uuid.UUID) -> Optional[Document]:
        return db.query(Document).filter(Document.id == id).first()

    def create(self, db: Session, *, obj_in: DocumentCreate) -> Document:
        db_obj = Document(
            user_id=obj_in.user_id,
            filename=obj_in.filename,
            stored_filename=obj_in.stored_filename,
            size=obj_in.size,
            mime_type=obj_in.mime_type,
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update_status(self, db: Session, *, db_obj: Document, status: DocumentStatus) -> Document:
        db_obj.status = status
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_multi_by_owner(self, db: Session, *, user_id: str, skip: int = 0, limit: int = 100) -> list[Document]:
        return (
            db.query(Document)
            .filter(Document.user_id == user_id)
            .order_by(Document.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

document = CRUDDocument()
