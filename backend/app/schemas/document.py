from pydantic import BaseModel


class DocumentResponse(BaseModel):

    id: str
    organization_id: str
    workspace_id: str

    original_filename: str
    file_size: int

    total_pages: int
    total_chunks: int

    status: str

    uploaded_by: str
    created_at: str


class DocumentListResponse(BaseModel):

    items: list[DocumentResponse]

    total: int
    page: int
    limit: int