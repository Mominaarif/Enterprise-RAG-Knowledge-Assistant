
from bson import ObjectId
from datetime import datetime, timezone

from app.db.mongodb import database


class DocumentRepository:

    collection = database.documents

    @classmethod
    async def create(cls, document_data):

        result = await cls.collection.insert_one(
            document_data
        )

        return str(result.inserted_id)

    @classmethod
    async def get_by_id(
        cls,
        document_id,
        organization_id,
        workspace_id
    ):

        if not ObjectId.is_valid(document_id):
            return None

        return await cls.collection.find_one({
            "_id": ObjectId(document_id),
            "organization_id": organization_id,
            "workspace_id": workspace_id
        })

    @classmethod
    async def update_status(
        cls,
        document_id,
        status,
        total_pages=0,
        total_chunks=0,
        error_message=None
    ):

        await cls.collection.update_one(
            {"_id": ObjectId(document_id)},
            {
                "$set": {
                    "status": status,
                    "total_pages": total_pages,
                    "total_chunks": total_chunks,
                    "error_message": error_message,
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )

    @classmethod
    async def list_documents(
        cls,
        organization_id,
        workspace_id
    ):

        cursor = cls.collection.find({
            "organization_id": organization_id,
            "workspace_id": workspace_id
        }).sort("created_at", -1)

        return await cursor.to_list(length=100)

    @classmethod
    async def save_chunks(cls, chunk_records):

        if not chunk_records:
            return 0

        result = await database.document_chunks.insert_many(
            chunk_records,
            ordered=True
        )

        return len(result.inserted_ids)