import uuid
import logging
from pathlib import Path
from sqlalchemy.orm import Session

from app.crud import crud_document, crud_analysis
from app.services import ai_service
from app.models.document import DocumentStatus
from app.models.analysis import AnalysisKind
from app.core.database import SessionLocal
from app.core.config import settings

log = logging.getLogger(__name__)

async def process_document_analysis(document_id: uuid.UUID, tasks: list[AnalysisKind]):
    """
    The main background task to process a document.
    """
    log.info(f"Starting analysis for document {document_id} with tasks: {tasks}")
    db: Session = SessionLocal()

    try:
        document = crud_document.document.get(db, id=document_id)
        if not document:
            log.error(f"Document {document_id} not found for analysis.")
            return

        # 1. Update status to PROCESSING
        crud_document.document.update_status(db, db_obj=document, status=DocumentStatus.PROCESSING)

        # 2. Get text from document (transcribe or read)
        # This part needs the saved file path. We need to adjust the service/model to store it.
        # For now, we assume a naming convention. This is a simplification.
        # A better way would be to store the unique file path in the Document model.
        # Let's assume the document service stored the file with its db id.
        # I will have to refactor the document service later.
        # For now, let's find a file in uploads. This is not robust.
        # Let's assume the service returns the path, and the endpoint passes it to the task.
        # This is getting complicated. Let's simplify for now and assume we can find the file.
        # I will have to come back to this.

        # FAKE PATH for now
        # In a real scenario, the document object would have a `file_path` attribute.
        # I will add this field to the model later. For now, this is a placeholder.
        # Let's assume the filename in the DB is the unique one on disk.

        # Let's modify the service to return the unique path, and store it.
        # I need to go back and modify the document model and service.
        # This is important for the task to work.

        # Let's assume for now that the file exists and we can get its content.
        # This is a major simplification to get the task structure in place.
        # I will add a TODO to fix this.

        # 2. Get text from document (transcribe or read)
        file_path = Path(settings.UPLOAD_DIR) / document.stored_filename
        if not file_path.exists():
            log.error(f"File {file_path} for document {document.id} not found.")
            raise FileNotFoundError(f"File for document {document.id} not found.")

        text_content = ""
        if document.mime_type.startswith('audio') or document.mime_type.startswith('video'):
            log.info(f"Transcribing audio/video file for document {document.id}")
            text_content = await ai_service.transcribe_audio_file(file_path)
        elif document.mime_type == 'application/pdf':
            log.info(f"Extracting text from PDF for document {document.id}")
            # This is a simple text extraction. A more robust solution would use OCR.
            import pypdf
            try:
                reader = pypdf.PdfReader(file_path)
                for page in reader.pages:
                    text_content += page.extract_text() + "\n"
            except Exception as e:
                log.error(f"Failed to extract text from PDF {document.id}: {e}")
                raise ValueError("Could not extract text from PDF.")
        else: # Plain text, markdown, etc.
            log.info(f"Reading text file for document {document.id}")
            with open(file_path, 'r', encoding='utf-8') as f:
                text_content = f.read()

        # 3. Perform requested analyses
        for task_kind in tasks:
            log.info(f"Performing task {task_kind.value} for document {document.id}")
            analysis_result = await ai_service.analyze_text(text_content, task_kind)

            # The result from analyze_text is the payload itself
            crud_analysis.analysis.create(
                db,
                document_id=document.id,
                kind=task_kind,
                payload=analysis_result
            )

        # 4. Update status to DONE and increment usage
        crud_document.document.update_status(db, db_obj=document, status=DocumentStatus.DONE)

        # Increment usage count
        current_period = datetime.utcnow().date().replace(day=1)
        # TODO: Add logic to calculate and increment minutes for audio files
        crud_usage.usage.increment_usage(db, user_id=document.user_id, period=current_period, docs=1)

        log.info(f"Successfully finished analysis for document {document.id}")

    except Exception as e:
        log.error(f"Error processing document {document_id}: {e}", exc_info=True)
        # Ensure document object exists before trying to update status
        document = crud_document.document.get(db, id=document_id)
        if document:
            crud_document.document.update_status(db, db_obj=document, status=DocumentStatus.ERROR)
    finally:
        db.close()
