
# # import os
# # import uuid
# # import hashlib

# # from pathlib import Path
# # from bson import ObjectId

# # from fastapi import (
# #     APIRouter,
# #     UploadFile,
# #     File,
# #     Form,
# #     HTTPException,
# #     BackgroundTasks
# # )

# # from app.core.config import settings
# # from app.models.document import create_document_record

# # from app.repositories.document_repository import (
# #     DocumentRepository
# # )

# # from app.rag.ingestion import process_document

# # router = APIRouter(
# #     prefix="/documents",
# #     tags=["Documents"]
# # )


# # @router.post("/upload")
# # async def upload_document(
# #     background_tasks: BackgroundTasks,

# #     organization_id: str = Form(...),
# #     workspace_id: str = Form(...),

# #     file: UploadFile = File(...)
# # ):

# #     if not ObjectId.is_valid(organization_id):
# #         raise HTTPException(400, "Invalid organization ID")

# #     if not ObjectId.is_valid(workspace_id):
# #         raise HTTPException(400, "Invalid workspace ID")

# #     if not file.filename or not file.filename.lower().endswith(".pdf"):
# #         raise HTTPException(400, "Only PDF files are supported")

# #     os.makedirs(settings.UPLOAD_DIRECTORY, exist_ok=True)

# #     unique_name = f"{uuid.uuid4().hex}.pdf"

# #     file_path = str(
# #         Path(settings.UPLOAD_DIRECTORY) / unique_name
# #     )

# #     content = await file.read(
# #         settings.MAX_UPLOAD_SIZE + 1
# #     )

# #     if len(content) > settings.MAX_UPLOAD_SIZE:
# #         raise HTTPException(413, "PDF exceeds maximum size")

# #     # Check PDF signature
# #     if not content.startswith(b"%PDF-"):
# #         raise HTTPException(400, "Invalid PDF file")

# #     if not content:
# #         raise HTTPException(400, "Empty file")

# #     file_hash = hashlib.sha256(content).hexdigest()

# #     try:

# #         with open(file_path, "wb") as buffer:
# #             buffer.write(content)

# #         document_data = create_document_record(
# #             filename=unique_name,
# #             original_filename=file.filename,
# #             file_path=file_path,
# #             file_size=len(content),
# #             organization_id=ObjectId(organization_id),
# #             workspace_id=ObjectId(workspace_id),
# #             uploaded_by=None
# #         )

# #         document_data["file_hash"] = file_hash

# #         document_id = await DocumentRepository.create(
# #             document_data
# #         )

# #         background_tasks.add_task(
# #             process_document,
# #             document_id,
# #             file_path,
# #             ObjectId(organization_id),
# #             ObjectId(workspace_id)
# #         )

# #         return {
# #             "message": "Document uploaded successfully",
# #             "document_id": document_id,
# #             "status": "uploaded"
# #         }

# #     except Exception:

# #         if os.path.exists(file_path):
# #             os.remove(file_path)

# #         raise HTTPException(
# #             status_code=500,
# #             detail="Document upload failed"
# #         )

# # @router.get("/{document_id}/status")
# # async def get_document_status(
# #     document_id: str,
# #     organization_id: str,
# #     workspace_id: str
# # ):

# #     if not all(
# #         ObjectId.is_valid(value)
# #         for value in [
# #             document_id,
# #             organization_id,
# #             workspace_id
# #         ]
# #     ):
# #         raise HTTPException(400, "Invalid ID")

# #     document = await DocumentRepository.get_by_id(
# #         document_id,
# #         ObjectId(organization_id),
# #         ObjectId(workspace_id)
# #     )

# #     if not document:
# #         raise HTTPException(404, "Document not found")

# #     return {
# #         "document_id": str(document["_id"]),
# #         "filename": document["original_filename"],
# #         "status": document["status"],
# #         "total_pages": document["total_pages"],
# #         "total_chunks": document["total_chunks"],
# #         "error_message": document["error_message"]
# #     }

import hashlib
import uuid
from bson import ObjectId
import asyncio

from pathlib import Path
from datetime import datetime, timezone

import pymupdf

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    UploadFile,
    File,
    HTTPException,
    Query,
    status
)

from pymongo.errors import DuplicateKeyError

from app.core.config import settings

from app.core.dependencies import (
    get_workspace_context,
    require_workspace_roles
)

from app.db.mongodb import database

from app.models.document import create_document_record

from app.services.ingestion_service import IngestionService

from app.repositories.document_repository import (
    DocumentRepository
)
from app.rag.ingestion import process_document


router = APIRouter(
    prefix="/workspaces/{workspace_id}/documents",
    tags=["Documents"]
)

document_repo = DocumentRepository()

documents_collection = database["documents"]

ALLOWED_EXTENSION = ".pdf"
PDF_SIGNATURE = b"%PDF-"
CHUNK_SIZE = 1024 * 1024  # 1 MB


def get_upload_directory() -> Path:

    directory = Path(settings.UPLOAD_DIRECTORY).resolve()

    directory.mkdir(
        parents=True,
        exist_ok=True
    )

    return directory


async def read_and_validate_pdf(upload: UploadFile) -> tuple[bytes, int, str]:

    """Streams, hashes, and validates a PDF upload in a single pass."""

    original_filename = upload.filename or ""

    if Path(original_filename).suffix.lower() != ALLOWED_EXTENSION:
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    max_size = settings.MAX_UPLOAD_SIZE
    content = bytearray()
    hasher = hashlib.sha256()

    while True:

        remaining = max_size + 1 - len(content)

        if remaining <= 0:
            raise HTTPException(
                status_code=413,
                detail="File exceeds the maximum upload size"
            )

        chunk = await upload.read(min(CHUNK_SIZE, remaining))
        if not chunk:
            break

        # Fail fast on the very first chunk if signature doesn't match
        if not content and not chunk.startswith(PDF_SIGNATURE):
            raise HTTPException(status_code=400, detail="Invalid PDF file signature")

        content.extend(chunk)
        hasher.update(chunk)

    if not content:
        raise HTTPException(status_code=400, detail="Uploaded PDF file is empty")
        
    if len(content) > max_size:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the maximum upload size"
        )

    pdf_bytes = bytes(content)
    # file_hash = hasher.hexdigest()

###################################################
#                                                 #
#   if not pdf_bytes.startswith(PDF_SIGNATURE):   #
#       raise HTTPException(                      #
#           status_code=400,                      #
#           detail="Invalid PDF file signature"   #
#       )                                         #
###################################################
    try:
        with pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        ) as pdf:

            if pdf.is_encrypted:
                raise HTTPException(
                    status_code=400,
                    detail="Password-protected PDFs are not supported"
                )

            page_count = pdf.page_count

            if page_count == 0:
                raise HTTPException(
                    status_code=400,
                    detail="PDF contains no pages"
                )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a readable PDF"
        )

    return pdf_bytes, page_count, hasher.hexdigest()


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    workspace_id: str,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    context=Depends(
        require_workspace_roles("owner", "admin", "member")
    )
):

    pdf_bytes, page_count, file_hash = await read_and_validate_pdf(file)

    upload_directory = get_upload_directory()
    
    # Sanitize display filename and generate an isolated internal storage path
    original_filename = Path(file.filename or "document.pdf").name[:255]
    stored_filename = f"{uuid.uuid4().hex}.pdf"
    storage_path = upload_directory / stored_filename


    org_oid = ObjectId(context["organization_id"])
    workspace_oid = ObjectId(context["workspace"]["_id"])
    user_oid = ObjectId(context["user"]["_id"])
    
    document = create_document_record(
        # organization_id=context["organization_id"],
        # workspace_id=context["workspace"]["_id"],
        # uploaded_by=context["user"]["_id"],
        organization_id=org_oid,
        workspace_id=workspace_oid,
        uploaded_by=user_oid,
        original_filename=original_filename,
        stored_filename=stored_filename,
        file_hash=file_hash,
        file_size=len(pdf_bytes)
    )

    document["total_pages"] = page_count

    try:
        # Offload blocking disk I/O to a worker thread
        await asyncio.to_thread(storage_path.write_bytes, pdf_bytes)
        saved_document = await document_repo.create(document)
    except DuplicateKeyError:
        storage_path.unlink(missing_ok=True)
        raise HTTPException(status_code=409, detail="Document already exists")
    except Exception:
        storage_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail="Unable to save uploaded document")

    # Trigger async RAG ingestion pipeline (extraction -> chunking -> embedding -> ChromaDB)
    background_tasks.add_task(     
        process_document,
        saved_document["_id"],
        str(storage_path),
        org_oid,
        workspace_oid,
    )

    return {
        "message": "Document uploaded successfully",
        "document": {
            "id": str(saved_document["_id"]),
            "organization_id": str(org_oid),
            "workspace_id": str(workspace_oid),
            "original_filename": original_filename,
            "file_size": len(pdf_bytes),
            "total_pages": page_count,
            "total_chunks": 0,
            "status": "uploaded",
            "uploaded_by": str(user_oid),
            "created_at": saved_document["created_at"]
        }
    }


@router.get("")
async def list_documents(
    workspace_id: str,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    context=Depends(get_workspace_context)
):

    result = await document_repo.list_for_workspace(
        organization_id=str(context["organization_id"]),
        workspace_id=workspace_id,
        page=page,
        limit=limit
    )

    return {
        "items": [
            {
                "id": str(doc["_id"]),
                "organization_id": str(doc["organization_id"]),
                "workspace_id": str(doc["workspace_id"]),
                "original_filename": doc["original_filename"],
                "file_size": doc["file_size"],
                "total_pages": doc["total_pages"],
                "total_chunks": doc["total_chunks"],
                "status": doc["status"],
                "uploaded_by": str(doc["uploaded_by"]),
                "created_at": doc["created_at"]
            }
            for doc in result["items"]
        ],
        "total": result["total"],
        "page": result["page"],
        "limit": result["limit"]
    }


@router.get("/{document_id}")
async def get_document(
    workspace_id: str,
    document_id: str,
    context=Depends(get_workspace_context)
):

    document = await document_repo.get_by_id(
        document_id=document_id,
        organization_id=str(context["organization_id"]),
        workspace_id=workspace_id
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "id": str(document["_id"]),
        "organization_id": str(document["organization_id"]),
        "workspace_id": str(document["workspace_id"]),
        "original_filename": document["original_filename"],
        "file_size": document["file_size"],
        "total_pages": document["total_pages"],
        "total_chunks": document["total_chunks"],
        "status": document["status"],
        "uploaded_by": str(document["uploaded_by"]),
        "created_at": document["created_at"]
    }


async def run_ingestion_safely(document_id: str):
    try:
        service = IngestionService()
        await service.ingest_document(document_id)

    except Exception:
        # The service already records failure details.
        # Keep the exception from crashing the background task.
        return


@router.post("/{document_id}/ingest", status_code=202)
async def start_document_ingestion(
    document_id: str,
    background_tasks: BackgroundTasks,
    context: dict = Depends(get_workspace_context),
):
    if not ObjectId.is_valid(document_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid document ID."
        )

    document = await documents_collection.find_one({
        "_id": ObjectId(document_id),
        "organization_id": ObjectId(context["organization_id"]),
        "workspace_id": ObjectId(context["workspace_id"]),
    })

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    if document.get("ingestion_status") in {
        "processing",
        "retrying"
    }:
        raise HTTPException(
            status_code=409,
            detail="Document ingestion is already in progress."
        )

    background_tasks.add_task(
        run_ingestion_safely,
        document_id
    )

    return {
        "document_id": document_id,
        "ingestion_status": "processing",
        "message": "Document ingestion has been queued."
    }


@router.post("/{document_id}/retry", status_code=202)
async def retry_document_ingestion(
    document_id: str,
    background_tasks: BackgroundTasks,
    context: dict = Depends(get_workspace_context),
):
    if not ObjectId.is_valid(document_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid document ID."
        )

    document = await documents_collection.find_one({
        "_id": ObjectId(document_id),
        "organization_id": ObjectId(context["organization_id"]),
        "workspace_id": ObjectId(context["workspace_id"]),
    })

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    if document.get("ingestion_status") in {
        "processing",
        "retrying"
    }:
        raise HTTPException(
            status_code=409,
            detail="Document is already being processed."
        )

    background_tasks.add_task(
        run_ingestion_safely,
        document_id
    )

    return {
        "document_id": document_id,
        "ingestion_status": "processing",
        "message": "Document retry has been queued."
    }


@router.get("/{document_id}/ingestion-status")
async def get_ingestion_status(
    document_id: str,
    context: dict = Depends(get_workspace_context),
):
    if not ObjectId.is_valid(document_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid document ID."
        )

    document = await documents_collection.find_one({
        "_id": ObjectId(document_id),
        "organization_id": ObjectId(context["organization_id"]),
        "workspace_id": ObjectId(context["workspace_id"]),
    })

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "document_id": document_id,
        "status": document.get("status", "uploaded"),
        "ingestion_status": document.get(
            "ingestion_status",
            "uploaded"
        ),
        "ingestion_attempts": document.get(
            "ingestion_attempts",
            0
        ),
        "page_count": document.get("page_count", 0),
        "chunk_count": document.get("chunk_count", 0),
        "ingestion_error": document.get("ingestion_error"),
        "ingestion_started_at": document.get(
            "ingestion_started_at"
        ),
        "ingestion_completed_at": document.get(
            "ingestion_completed_at"
        ),
        "ingestion_failed_at": document.get(
            "ingestion_failed_at"
        ),
    }