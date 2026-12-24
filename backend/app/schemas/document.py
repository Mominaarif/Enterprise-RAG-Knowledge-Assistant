
from pydantic import BaseModel
from datetime import datetime


class DocumentResponse(BaseModel):

    id: str
    filename: str
    original_filename: str

    workspace_id: str

    file_size: int
    total_pages: int
    total_chunks: int

    status: str

    created_at: datetime


class DocumentStatusResponse(BaseModel):

    document_id: str
    status: str
    total_pages: int
    total_chunks: int
    error_message: str | None = None
