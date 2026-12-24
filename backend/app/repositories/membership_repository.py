from bson import ObjectId

from app.db.mongodb import database
from app.models.membership import (
    create_membership_document
)


class MembershipRepository:

    collection = database.organization_members

    async def create(
        self,
        organization_id,
        user_id,
        role="member"
    ):

        document = create_membership_document(
            organization_id,
            user_id,
            role
        )

        result = await self.collection.insert_one(document)

        document["_id"] = result.inserted_id

        return document

    async def get_membership(
        self,
        organization_id: str,
        user_id: str
    ):

        if not (
            ObjectId.is_valid(organization_id)
            and ObjectId.is_valid(user_id)
        ):
            return None

        return await self.collection.find_one({
            "organization_id": ObjectId(organization_id),
            "user_id": ObjectId(user_id)
        })

    async def update_role(
        self,
        organization_id: str,
        user_id: str,
        role: str
    ):

        result = await self.collection.update_one(
            {
                "organization_id": ObjectId(organization_id),
                "user_id": ObjectId(user_id)
            },
            {"$set": {"role": role}}
        )

        return result.modified_count > 0