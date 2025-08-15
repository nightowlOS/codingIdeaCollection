import uuid
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.document import Document as DocumentSchema, DocumentStatusResponse, AnalysisRequest
from app.services import document_service
from app.core.auth import get_current_user
from app.models.user import User as UserModel
from typing import List

router = APIRouter()

@router.get("/", response_model=List[DocumentSchema])
async def list_documents(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100,
):
    """
    Lists all documents for the current user.
    """
    documents = crud_document.document.get_multi_by_owner(
        db, user_id=current_user.id, skip=skip, limit=limit
    )
    return documents

@router.post("/upload", response_model=DocumentSchema, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    """
    Uploads a document for processing.
    """
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No filename provided.")

    try:
        document = document_service.create_document_with_file(
            db=db, file=file, user_id=current_user.id
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Failed to upload document: {e}", exc_info=True)
        # Generic error for unexpected issues during file save or DB operation
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not process file.")

    return document

from fastapi import BackgroundTasks
from app.crud import crud_document
from app.tasks import process_document_analysis

from app.core.quota import requires_doc_quota

@router.post("/{document_id}/analyze", status_code=status.HTTP_202_ACCEPTED, dependencies=[Depends(requires_doc_quota)])
async def analyze_document(
    document_id: uuid.UUID,
    analysis_request: AnalysisRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    """
    Starts the analysis of a previously uploaded document.
    """
    document = crud_document.document.get(db, id=document_id)
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    if document.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to access this document")

    background_tasks.add_task(
        process_document_analysis,
        document_id=document.id,
        tasks=analysis_request.tasks
    )

    return {"message": "Analysis queued", "document_id": document_id, "tasks": analysis_request.tasks}

@router.get("/{document_id}/status", response_model=DocumentStatusResponse)
async def get_document_status(
    document_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    """
    Retrieves the status and results of a document analysis.
    """
    document = crud_document.document.get(db, id=document_id)
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    if document.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to access this document")

    # The response model will automatically format the analyses relationship
    return document
