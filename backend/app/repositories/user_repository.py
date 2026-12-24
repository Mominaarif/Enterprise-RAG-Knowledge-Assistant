from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from app.db.mongodb import database
from app.models.user import create_user_document


class UserRepository:

    collection = database.users

    async def get_by_email(self, email: str):

        return await self.collection.find_one({
            "email": email.lower().strip()
        })

    async def get_by_id(self, user_id: str):

        if not ObjectId.is_valid(user_id):
            return None

        return await self.collection.find_one({
            "_id": ObjectId(user_id)
        })

    async def create(
        self,
        full_name: str,
        email: str,
        password_hash: str
    ):

        document = create_user_document(
            full_name,
            email,
            password_hash
        )

        result = await self.collection.insert_one(document)

        document["_id"] = result.inserted_id

        return document

    async def create_if_unique(
        self,
        full_name: str,
        email: str,
        password_hash: str
    ):

        try:
            return await self.create(
                full_name,
                email,
                password_hash
            )

        except DuplicateKeyError:
            return None