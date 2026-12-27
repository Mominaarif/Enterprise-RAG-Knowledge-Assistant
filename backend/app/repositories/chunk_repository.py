from datetime import datetime, timezone
from bson import ObjectId
from pymongo import UpdateOne

from app.db.mongodb import database


class ChunkRepository:

    def __init__(self):
        self.collection = database["document_chunks"]

    async def upsert_many(self, chunks: list[dict]) -> None:

        if not chunks:
            return

        now = datetime.now(timezone.utc)
        operations = []

        for chunk in chunks:

            record = {
                "chunk_id": chunk["chunk_id"],
                "document_id": ObjectId(chunk["document_id"]),
                "organization_id": ObjectId(
                    chunk["organization_id"]
                ),
                "workspace_id": ObjectId(chunk["workspace_id"]),
                "chunk_index": chunk["chunk_index"],
                "page_number": chunk["page_number"],
                "page_start": chunk["page_start"],
                "page_end": chunk["page_end"],
                "filename": chunk["filename"],
                "content": chunk["content"],
                "char_count": chunk["char_count"],
                "vector_id": chunk["chunk_id"],
                "embedding_model": None,
                "vector_status": "pending",
                "updated_at": now,
                "char_start": chunk["char_start"],
                "char_end": chunk["char_end"],
            }

            operations.append(
                UpdateOne(
                    {"chunk_id": chunk["chunk_id"]},
                    {
                        "$set": record,
                        "$setOnInsert": {
                            "created_at": now
                        }
                    },
                    upsert=True
                )
            )

        await self.collection.bulk_write(
            operations,
            ordered=False
        )

    async def mark_embedded(
        self,
        document_id: str,
        embedding_model: str
    ) -> None:

        await self.collection.update_many(
            {"document_id": ObjectId(document_id)},
            {
                "$set": {
                    "embedding_model": embedding_model,
                    "vector_status": "stored",
                    "updated_at": datetime.now(timezone.utc),
                }
            }
        )

    async def delete_stale_chunks(
        self,
        document_id: str,
        valid_chunk_ids: list[str]
    ) -> None:

        await self.collection.delete_many({
            "document_id": ObjectId(document_id),
            "chunk_id": {"$nin": valid_chunk_ids}
        })

    async def count_for_document(self, document_id: str) -> int:

        return await self.collection.count_documents({
            "document_id": ObjectId(document_id)
        })