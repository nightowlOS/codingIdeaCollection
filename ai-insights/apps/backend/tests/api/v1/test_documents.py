import io
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.core.config import settings

def test_upload_document(test_client: TestClient, db_session: Session, mock_user: User, monkeypatch):
    """
    Tests the successful upload of a document.
    """
    # Use monkeypatch to override the UPLOAD_DIR setting for this test
    # We don't need tmp_path since the directory is created if not exists.
    # Let's use a subdirectory in the existing tmp folders.
    test_upload_dir = "/tmp/test_uploads"
    Path(test_upload_dir).mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(settings, "UPLOAD_DIR", test_upload_dir)

    file_content = b"This is a test document."
    file_wrapper = io.BytesIO(file_content)

    response = test_client.post(
        "/api/v1/documents/upload",
        files={"file": ("test.txt", file_wrapper, "text/plain")}
    )

    assert response.status_code == 201
    data = response.json()
    assert data["filename"] == "test.txt"
    assert data["mime_type"] == "text/plain"
    assert data["size"] == len(file_content)
    assert "id" in data

    import uuid

    # Verify the file was "saved" (we can't check the filesystem easily,
    # but we can check the DB record)
    from app.crud import crud_document
    doc_id = uuid.UUID(data["id"])
    doc = crud_document.document.get(db_session, id=doc_id)
    assert doc is not None
    assert doc.filename == "test.txt"
    assert doc.user_id == mock_user.id
