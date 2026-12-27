from typing import Annotated

import jwt

from bson import ObjectId
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.security import decode_access_token
from app.db.mongodb import database

from app.repositories.membership_repository import (
    MembershipRepository
)
from app.repositories.workspace_repository import (
    WorkspaceRepository
)


bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme)
    ]
):

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise unauthorized

    try:
        payload = decode_access_token(
            credentials.credentials
        )

        user_id = payload["sub"]

        if not ObjectId.is_valid(user_id):
            raise unauthorized

        user = await database.users.find_one({
            "_id": ObjectId(user_id),
            "is_active": True
        })

        if not user:
            raise unauthorized

        return user

    except (jwt.InvalidTokenError, KeyError, TypeError):
        raise unauthorized

async def get_organization_membership(
    organization_id: str,
    current_user=Depends(get_current_user)
):

    if not ObjectId.is_valid(organization_id):
        raise HTTPException(
            status_code=404,
            detail="Organization not found"
        )

    membership = await MembershipRepository().get_membership(
        organization_id,
        str(current_user["_id"])
    )

    if not membership:
        raise HTTPException(
            status_code=403,
            detail="You are not a member of this organization"
        )

    return {
        "organization_id": ObjectId(organization_id),
        "user": current_user,
        "membership": membership
    }

def require_organization_roles(*allowed_roles: str):

    async def permission_check(
        organization_id: str,
        current_user=Depends(get_current_user)
    ):

        membership = await MembershipRepository().get_membership(
            organization_id,
            str(current_user["_id"])
        )

        if not membership:
            raise HTTPException(
                status_code=403,
                detail="Organization access denied"
            )

        if membership["role"] not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions"
            )

        return {
            "user": current_user,
            "membership": membership
        }

    return permission_check

async def get_workspace_context(
    workspace_id: str,
    current_user=Depends(get_current_user)
):

    if not ObjectId.is_valid(workspace_id):
        raise HTTPException(
            status_code=404,
            detail="Workspace not found"
        )

    workspace = await WorkspaceRepository().get_by_id(
        workspace_id
    )

    if not workspace:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found"
        )

    organization_id = str(workspace["organization_id"])

    membership = await MembershipRepository().get_membership(
        organization_id,
        str(current_user["_id"])
    )

    if not membership:
        # Return 404 to avoid revealing the existence of
        # another organization's workspace.
        raise HTTPException(
            status_code=404,
            detail="Workspace not found"
        )

    return {
        # "workspace": workspace,
        # "organization_id": workspace["organization_id"],
        # "user": current_user,
        # "membership": membership
        "workspace": workspace,
        "workspace_id": str(workspace["_id"]),
        "organization_id": str(workspace["organization_id"]),
        "user": current_user,
        "membership": membership,
    }


def require_workspace_roles(*allowed_roles: str):

    async def permission_check(
        context=Depends(get_workspace_context)
    ):

        if context["membership"]["role"] not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="Insufficient workspace permissions"
            )

        return context

    return permission_check