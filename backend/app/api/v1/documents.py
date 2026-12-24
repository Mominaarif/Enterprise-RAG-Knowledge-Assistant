
import os
import uuid
import hashlib

from pathlib import Path
from bson import ObjectId

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    HTTPException,
    BackgroundTasks
)

from app.core.config import settings
from app.models.document import create_document_record

from app.repositories.document_repository import (
    DocumentRepository
)

from app.rag.ingestion import process_document

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.post("/upload")
async def upload_document(
    background_tasks: BackgroundTasks,

    organization_id: str = Form(...),
    workspace_id: str = Form(...),

    file: UploadFile = File(...)
):

    if not ObjectId.is_valid(organization_id):
        raise HTTPException(400, "Invalid organization ID")

    if not ObjectId.is_valid(workspace_id):
        raise HTTPException(400, "Invalid workspace ID")

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")

    os.makedirs(settings.UPLOAD_DIRECTORY, exist_ok=True)

    unique_name = f"{uuid.uuid4().hex}.pdf"

    file_path = str(
        Path(settings.UPLOAD_DIRECTORY) / unique_name
    )

    content = await file.read(
        settings.MAX_UPLOAD_SIZE + 1
    )

    if len(content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(413, "PDF exceeds maximum size")

    # Check PDF signature
    if not content.startswith(b"%PDF-"):
        raise HTTPException(400, "Invalid PDF file")

    if not content:
        raise HTTPException(400, "Empty file")

    file_hash = hashlib.sha256(content).hexdigest()

    try:

        with open(file_path, "wb") as buffer:
            buffer.write(content)

        document_data = create_document_record(
            filename=unique_name,
            original_filename=file.filename,
            file_path=file_path,
            file_size=len(content),
            organization_id=ObjectId(organization_id),
            workspace_id=ObjectId(workspace_id),
            uploaded_by=None
        )

        document_data["file_hash"] = file_hash

        document_id = await DocumentRepository.create(
            document_data
        )

        background_tasks.add_task(
            process_document,
            document_id,
            file_path,
            ObjectId(organization_id),
            ObjectId(workspace_id)
        )

        return {
            "message": "Document uploaded successfully",
            "document_id": document_id,
            "status": "uploaded"
        }

    except Exception:

        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail="Document upload failed"
        )

@router.get("/{document_id}/status")
async def get_document_status(
    document_id: str,
    organization_id: str,
    workspace_id: str
):

    if not all(
        ObjectId.is_valid(value)
        for value in [
            document_id,
            organization_id,
            workspace_id
        ]
    ):
        raise HTTPException(400, "Invalid ID")

    document = await DocumentRepository.get_by_id(
        document_id,
        ObjectId(organization_id),
        ObjectId(workspace_id)
    )

    if not document:
        raise HTTPException(404, "Document not found")

    return {
        "document_id": str(document["_id"]),
        "filename": document["original_filename"],
        "status": document["status"],
        "total_pages": document["total_pages"],
        "total_chunks": document["total_chunks"],
        "error_message": document["error_message"]
    }