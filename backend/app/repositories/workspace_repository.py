from bson import ObjectId

from app.db.mongodb import database
from app.models.workspace import create_workspace_document


class WorkspaceRepository:

    collection = database.workspaces

    async def create(
        self,
        organization_id,
        name,
        description,
        created_by
    ):

        document = create_workspace_document(
            organization_id,
            name,
            description,
            created_by
        )

        result = await self.collection.insert_one(document)

        document["_id"] = result.inserted_id

        return document

    async def get_by_id(self, workspace_id: str):

        if not ObjectId.is_valid(workspace_id):
            return None

        return await self.collection.find_one({
            "_id": ObjectId(workspace_id)
        })

    async def get_for_organization(
        self,
        workspace_id: str,
        organization_id: str
    ):

        if not (
            ObjectId.is_valid(workspace_id)
            and ObjectId.is_valid(organization_id)
        ):
            return None

        return await self.collection.find_one({
            "_id": ObjectId(workspace_id),
            "organization_id": ObjectId(organization_id)
        })

    async def list_for_organization(
        self,
        organization_id: str
    ):

        cursor = self.collection.find({
            "organization_id": ObjectId(organization_id)
        }).sort("created_at", -1)

        return await cursor.to_list(length=100)

    async def update(
        self,
        workspace_id: str,
        organization_id: str,
        updates: dict
    ):

        if not updates:
            return False

        if "name" in updates:
            updates["name"] = updates["name"].strip()
            updates["name_normalized"] = updates["name"].casefold()

        from datetime import datetime, timezone
        updates["updated_at"] = datetime.now(timezone.utc)

        result = await self.collection.update_one(
            {
                "_id": ObjectId(workspace_id),
                "organization_id": ObjectId(organization_id)
            },
            {"$set": updates}
        )

        return result.matched_count > 0