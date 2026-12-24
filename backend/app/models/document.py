
from datetime import datetime, timezone


def create_document_record(
    filename: str,
    original_filename: str,
    file_path: str,
    file_size: int,
    organization_id,
    workspace_id,
    uploaded_by
):
    now = datetime.now(timezone.utc)

    return {
        "filename": filename,
        "original_filename": original_filename,
        "file_path": file_path,
        "file_size": file_size,

        "organization_id": organization_id,
        "workspace_id": workspace_id,
        "uploaded_by": uploaded_by,

        "status": "uploaded",
        "total_pages": 0,
        "total_chunks": 0,

        "error_message": None,

        "created_at": now,
        "updated_at": now
    }
