from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class IngestionResponse(BaseModel):
    document_id: str
    ingestion_status: Literal[
        "uploaded",
        "processing",
        "retrying",
        "completed",
        "failed"
    ]
    page_count: int = 0
    chunk_count: int = 0
    message: str


class IngestionStatusResponse(BaseModel):
    document_id: str
    status: str
    ingestion_status: str
    ingestion_attempts: int = 0
    page_count: int = 0
    chunk_count: int = 0
    ingestion_error: str | None = None
    ingestion_started_at: datetime | None = None
    ingestion_completed_at: datetime | None = None
    ingestion_failed_at: datetime | None = None