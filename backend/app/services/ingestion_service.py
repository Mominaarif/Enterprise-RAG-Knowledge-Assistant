import asyncio
import logging
from datetime import datetime, timezone
from pathlib import Path

from bson import ObjectId

from app.core.config import settings
from app.db.mongodb import database

from app.services.pdf_extraction_service import (
    PDFExtractionService
)
from app.services.chunking_service import ChunkingService
from app.services.embedding_service import EmbeddingService
from app.services.vector_store_service import VectorStoreService

from app.repositories.chunk_repository import ChunkRepository


logger = logging.getLogger(__name__)


class IngestionService:

    def __init__(self):
        self.pdf_service = PDFExtractionService()
        self.chunk_service = ChunkingService()
        self.embedding_service = EmbeddingService()
        self.vector_service = VectorStoreService()
        self.chunk_repository = ChunkRepository()

        self.documents = database["documents"]

    async def update_document(
        self,
        document_id: str,
        updates: dict
    ) -> None:

        updates["updated_at"] = datetime.now(timezone.utc)

        await self.documents.update_one(
            {"_id": ObjectId(document_id)},
            {"$set": updates}
        )

    async def ingest_document(
        self,
        document_id: str
    ) -> dict:

        document = await self.documents.find_one({
            "_id": ObjectId(document_id)
        })

        if not document:
            raise ValueError("Document not found.")

        upload_directory = Path(settings.UPLOAD_DIRECTORY)

        # Match this with the stored filename field created
        # by your secure PDF upload endpoint.
        file_path = upload_directory / document["stored_filename"]

        attempt = 0
        last_error = None

        await self.update_document(
            document_id,
            {
                "ingestion_status": "processing",
                "ingestion_started_at": datetime.now(timezone.utc),
                "ingestion_error": None,
            }
        )

        while attempt < settings.INGESTION_MAX_RETRIES:

            attempt += 1

            await self.update_document(
                document_id,
                {"ingestion_attempts": attempt}
            )

            try:
                result = await self._process_document(
                    document=document,
                    file_path=str(file_path)
                )

                await self.update_document(
                    document_id,
                    {
                        "status": "ready",
                        "ingestion_status": "completed",
                        "page_count": result["page_count"],
                        "chunk_count": result["chunk_count"],
                        "ingestion_error": None,
                        "ingestion_completed_at": (
                            datetime.now(timezone.utc)
                        ),
                    }
                )

                return result

            except Exception as exc:

                last_error = str(exc)

                logger.exception(
                    "Ingestion attempt %s failed for document %s",
                    attempt,
                    document_id
                )

                await self.update_document(
                    document_id,
                    {
                        "ingestion_status": "retrying",
                        "ingestion_error": last_error,
                    }
                )

                if attempt < settings.INGESTION_MAX_RETRIES:
                    await asyncio.sleep(2 ** attempt)

        await self.update_document(
            document_id,
            {
                "status": "failed",
                "ingestion_status": "failed",
                "ingestion_error": last_error,
                "ingestion_failed_at": datetime.now(timezone.utc),
            }
        )

        raise RuntimeError(
            f"Document ingestion failed after {attempt} attempts: "
            f"{last_error}"
        )

    async def _process_document(
        self,
        document: dict,
        file_path: str
    ) -> dict:

        document_id = str(document["_id"])
        organization_id = str(document["organization_id"])
        workspace_id = str(document["workspace_id"])
        filename = document["original_filename"]

        # Step 1: Extract page-aware text.
        pages = await asyncio.to_thread(
            self.pdf_service.extract_pages,
            file_path
        )

        # Step 2: Create chunks.
        chunks = self.chunk_service.create_chunks(
            pages=pages,
            document_id=document_id,
            organization_id=organization_id,
            workspace_id=workspace_id,
            filename=filename
        )

        if not chunks:
            raise ValueError(
                "No text chunks were generated from this PDF."
            )

        # Step 3: Save chunk metadata first.
        await self.chunk_repository.upsert_many(chunks)

        # Step 4: Generate embeddings.
        texts = [chunk["content"] for chunk in chunks]

        embeddings = await self.embedding_service.embed_documents(
            texts=texts,
            title=filename
        )

        # Step 5: Store vectors in ChromaDB.
        await asyncio.to_thread(
            self.vector_service.upsert_chunks,
            chunks,
            embeddings
        )

        # Step 6: Mark MongoDB chunk records as indexed.
        await self.chunk_repository.mark_embedded(
            document_id=document_id,
            embedding_model=settings.GEMINI_EMBEDDING_MODEL
        )

        # Step 7: Remove old chunks that no longer exist.
        valid_ids = [chunk["chunk_id"] for chunk in chunks]

        await self.chunk_repository.delete_stale_chunks(
            document_id=document_id,
            valid_chunk_ids=valid_ids
        )

        # Remove stale vectors from a previous ingestion.
        await asyncio.to_thread(
            self.vector_service.remove_stale_document_vectors,
            document_id,
            valid_ids
        )

        return {
            "document_id": document_id,
            "page_count": len(pages),
            "chunk_count": len(chunks),
            "embedding_model": settings.GEMINI_EMBEDDING_MODEL,
        }