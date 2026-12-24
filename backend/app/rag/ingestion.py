
from datetime import datetime, timezone

from app.rag.loader import extract_pdf_pages
from app.rag.chunker import create_chunks

from app.rag.embeddings import (
    generate_document_embeddings
)

from app.rag.vector_store import store_vectors

from app.db.mongodb import database

from app.repositories.document_repository import (
    DocumentRepository
)


async def process_document(
    document_id: str,
    file_path: str,
    organization_id,
    workspace_id
):

    try:

        # 1. Update processing status
        await DocumentRepository.update_status(
            document_id,
            "processing"
        )

        # 2. Extract PDF
        pages = extract_pdf_pages(file_path)

        # 3. Create chunks
        chunks = create_chunks(pages)

        if not chunks:
            raise ValueError("No chunks generated")

        # 4. Prepare embedding input
        texts = [
            chunk["content"]
            for chunk in chunks
        ]

        # 5. Generate embeddings
        vectors = await generate_document_embeddings(
            texts
        )

        # 6. Generate stable chunk IDs
        chunk_ids = [
            f"{document_id}_chunk_{index}"
            for index in range(len(chunks))
        ]

        # 7. Prepare metadata
        metadatas = []

        for index, chunk in enumerate(chunks):

            metadatas.append({
                "document_id": document_id,
                "organization_id": str(organization_id),
                "workspace_id": str(workspace_id),
                "page_number": chunk["page_number"],
                "chunk_index": index
            })

        # 8. Store vectors
        store_vectors(
            chunk_ids=chunk_ids,
            texts=texts,
            vectors=vectors,
            metadatas=metadatas
        )

        # 9. Prepare MongoDB records
        now = datetime.now(timezone.utc)

        chunk_records = []

        for index, chunk in enumerate(chunks):

            chunk_records.append({
                "document_id": document_id,
                "organization_id": organization_id,
                "workspace_id": workspace_id,

                "chunk_index": index,
                "page_number": chunk["page_number"],

                "start_index": chunk["start_index"],

                "vector_id": chunk_ids[index],

                "content_preview": (
                    chunk["content"][:250]
                ),

                "created_at": now
            })

        # 10. Save chunk metadata
        await DocumentRepository.save_chunks(
            chunk_records
        )

        # 11. Mark document processed
        await DocumentRepository.update_status(
            document_id=document_id,
            status="processed",
            total_pages=len(pages),
            total_chunks=len(chunks)
        )

        return {
            "document_id": document_id,
            "status": "processed",
            "total_pages": len(pages),
            "total_chunks": len(chunks)
        }

    except Exception as error:

        await DocumentRepository.update_status(
            document_id=document_id,
            status="failed",
            error_message=str(error)[:1000]
        )

        raise
