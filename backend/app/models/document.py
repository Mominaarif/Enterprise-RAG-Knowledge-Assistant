
# from datetime import datetime, timezone


# def create_document_record(
#     filename: str,
#     original_filename: str,
#     file_path: str,
#     file_size: int,
#     organization_id,
#     workspace_id,
#     uploaded_by
# ) -> dict:
#     now = datetime.now(timezone.utc)

#     return {
#         "organization_id": organization_id,
#         "workspace_id": workspace_id,
#         "uploaded_by": uploaded_by,
#         "original_filename": original_filename,

#         "filename": filename,
#         "file_path": file_path,
#         "file_size": file_size,

       

#         "status": "uploaded",
#         "total_pages": 0,
#         "total_chunks": 0,

#         "error_message": None,

#         "created_at": now,
#         "updated_at": now
#     }


# from datetime import datetime, timezone


# def create_document_record(
#     organization_id,
#     workspace_id,
#     uploaded_by,
#     original_filename: str,
#     stored_filename: str,
#     file_hash: str,
#     file_size: int
# ) -> dict:

#     now = datetime.now(timezone.utc)

#     return {
#         "organization_id": organization_id,
#         "workspace_id": workspace_id,
#         "uploaded_by": uploaded_by,
#         "original_filename": original_filename,
#         "stored_filename": stored_filename,
#         "file_hash": file_hash,
#         "file_size": file_size,
#         "total_pages": 0,
#         "total_chunks": 0,
#         "status": "uploaded",
#         "processing_error": None,
#         "created_at": now,
#         "updated_at": now,
#     }

from datetime import datetime, timezone


def create_document_record(
    organization_id,
    workspace_id,
    uploaded_by,
    original_filename: str,
    stored_filename: str,
    file_hash: str,
    file_size: int
) -> dict:

    now = datetime.now(timezone.utc)

    return {
        "organization_id": organization_id,
        "workspace_id": workspace_id,
        "uploaded_by": uploaded_by,
        "original_filename": original_filename,
        "stored_filename": stored_filename,
        "file_hash": file_hash,
        "file_size": file_size,
        "total_pages": 0,
        "total_chunks": 0,
        "status": "uploaded",
        "processing_error": None,
        "created_at": now,
        "updated_at": now,

        "ingestion_status": "uploaded",
        "ingestion_attempts": 0,
        "ingestion_error": None,
        "page_count": 0,
        "chunk_count": 0,
    }
