from bson import ObjectId

from app.db.mongodb import database
from app.models.organization import (
    create_organization_document
)


class OrganizationRepository:

    collection = database.organizations

    async def create(self, name: str, owner_id):

        document = create_organization_document(
            name,
            owner_id
        )

        result = await self.collection.insert_one(document)

        document["_id"] = result.inserted_id

        return document

    async def get_by_id(self, organization_id: str):

        if not ObjectId.is_valid(organization_id):
            return None

        return await self.collection.find_one({
            "_id": ObjectId(organization_id)
        })

    async def update_name(
        self,
        organization_id: str,
        name: str
    ):

        if not ObjectId.is_valid(organization_id):
            return False

        result = await self.collection.update_one(
            {"_id": ObjectId(organization_id)},
            {"$set": {"name": name.strip()}}
        )

        return result.modified_count > 0