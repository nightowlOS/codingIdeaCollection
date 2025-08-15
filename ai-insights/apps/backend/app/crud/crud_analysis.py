from sqlalchemy.orm import Session
from app.models.analysis import Analysis, AnalysisKind
from app.schemas.document import AnalysisResult # This is not a perfect fit, let's create a proper schema

# A more specific schema for creation might be needed, but for now this is ok
from app.models.analysis import Analysis as AnalysisModel

class CRUDAnalysis:
    def create(self, db: Session, *, document_id: str, kind: AnalysisKind, payload: dict) -> AnalysisModel:
        db_obj = AnalysisModel(
            document_id=document_id,
            kind=kind,
            payload=payload
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

analysis = CRUDAnalysis()
