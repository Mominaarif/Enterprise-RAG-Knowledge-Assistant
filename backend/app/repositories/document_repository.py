from bson import ObjectId
from datetime import datetime, timezone

from app.db.mongodb import database


class DocumentRepository:

    collection = database.documents

    async def create(self, document: dict):

        result = await self.collection.insert_one(document)

        document["_id"] = result.inserted_id

        return document

    async def get_by_id(
        self,
        document_id: str,
        organization_id: str,
        workspace_id: str
    ):

        if not all(
            ObjectId.is_valid(value)
            for value in (
                document_id,
                organization_id,
                workspace_id
            )
        ):
            return None

        return await self.collection.find_one({
            "_id": ObjectId(document_id),
            "organization_id": ObjectId(organization_id),
            "workspace_id": ObjectId(workspace_id)
        })

    async def list_for_workspace(
        self,
        organization_id: str,
        workspace_id: str,
        page: int = 1,
        limit: int = 20
    ):

        query = {
            "organization_id": ObjectId(organization_id),
            "workspace_id": ObjectId(workspace_id)
        }

        total = await self.collection.count_documents(query)

        cursor = (
            self.collection.find(query)
            .sort("created_at", -1)
            .skip((page - 1) * limit)
            .limit(limit)
        )

        items = await cursor.to_list(length=limit)

        return {
            "items": items,
            "total": total,
            "page": page,
            "limit": limit
        }

    async def update_status(
        self,
        document_id: str,
        organization_id: str,
        workspace_id: str,
        status: str,
        error: str | None = None
    ):

        result = await self.collection.update_one(
            {
                "_id": ObjectId(document_id),
                "organization_id": ObjectId(organization_id),
                "workspace_id": ObjectId(workspace_id)
            },
            {
                "$set": {
                    "status": status,
                    "processing_error": error,
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )

        return result.matched_count > 0