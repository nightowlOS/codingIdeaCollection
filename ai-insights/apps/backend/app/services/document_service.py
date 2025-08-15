import shutil
import uuid
from pathlib import Path
from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.crud import crud_document
from app.schemas.document import DocumentCreate
from app.models.document import Document
from app.core.config import settings

def create_document_with_file(db: Session, *, file: UploadFile, user_id: str) -> Document:
    """
    Saves the uploaded file and creates a document record in the database.
    """
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    if not file.filename:
        # This case should be handled in the API layer, but as a safeguard:
        raise ValueError("Filename cannot be empty")

    # Generate a unique filename to prevent collisions
    file_extension = Path(file.filename).suffix
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = Path(settings.UPLOAD_DIR) / unique_filename

    # Save the file to the uploads directory
    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    finally:
        file.file.close()

    # Create the document record in the database
    document_in = DocumentCreate(
        filename=file.filename,  # Store the original filename
        stored_filename=unique_filename, # Store the name on disk
        size=file_path.stat().st_size,
        mime_type=file.content_type or "application/octet-stream",
        user_id=user_id
    )

    db_document = crud_document.document.create(db=db, obj_in=document_in)

    return db_document
