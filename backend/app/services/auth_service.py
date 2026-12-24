from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from app.repositories.user_repository import UserRepository
from app.repositories.organization_repository import (
    OrganizationRepository
)
from app.repositories.membership_repository import (
    MembershipRepository
)
from app.repositories.workspace_repository import (
    WorkspaceRepository
)

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)


class AuthService:

    def __init__(self):

        self.users = UserRepository()
        self.organizations = OrganizationRepository()
        self.memberships = MembershipRepository()
        self.workspaces = WorkspaceRepository()

    async def register(
        self,
        full_name: str,
        email: str,
        password: str,
        organization_name: str
    ):

        normalized_email = email.lower().strip()

        existing_user = await self.users.get_by_email(
            normalized_email
        )

        if existing_user:
            raise ValueError("Email already registered")

        password_digest = hash_password(password)

        user = None
        organization = None

        try:
            user = await self.users.create(
                full_name,
                normalized_email,
                password_digest
            )

            user_id = user["_id"]

            organization = await self.organizations.create(
                organization_name,
                user_id
            )

            organization_id = organization["_id"]

            await self.memberships.create(
                organization_id,
                user_id,
                role="owner"
            )

            await self.workspaces.create(
                organization_id=organization_id,
                name="General Knowledge Base",
                description="Default organization workspace",
                created_by=user_id
            )

            token = create_access_token(str(user_id))

            return {
                "access_token": token,
                "token_type": "bearer",
                "user": user,
                "organization": organization,
                "role": "owner"
            }

        except DuplicateKeyError:
            # The email or membership may have been created
            # concurrently. Clean up incomplete registration.
            if organization:
                await self.organizations.collection.delete_one({
                    "_id": organization["_id"]
                })

            if user:
                await self.users.collection.delete_one({
                    "_id": user["_id"]
                })

            raise ValueError("Account could not be created")

        except Exception:
            # This is a compensating cleanup, not a transaction.
            # MongoDB standalone deployments do not support
            # multi-document transactions.
            if organization:
                await self.organizations.collection.delete_one({
                    "_id": organization["_id"]
                })

            if user:
                await self.users.collection.delete_one({
                    "_id": user["_id"]
                })

            raise

    async def login(self, email: str, password: str):

        user = await self.users.get_by_email(
            email.lower().strip()
        )

        if not user or not user.get("is_active"):
            raise ValueError("Invalid email or password")

        if not verify_password(
            password,
            user["password_hash"]
        ):
            raise ValueError("Invalid email or password")

        # Find one organization membership for the initial login.
        membership = await self.memberships.collection.find_one({
            "user_id": user["_id"]
        })

        if not membership:
            raise ValueError("User has no organization membership")

        organization = await self.organizations.get_by_id(
            str(membership["organization_id"])
        )

        if not organization:
            raise ValueError("Organization not found")

        token = create_access_token(str(user["_id"]))

        return {
            "access_token": token,
            "token_type": "bearer",
            "user": user,
            "organization": organization,
            "role": membership["role"]
        }