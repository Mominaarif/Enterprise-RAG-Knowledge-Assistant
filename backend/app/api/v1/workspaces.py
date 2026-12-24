from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId

from app.db.mongodb import database

from app.core.dependencies import (
    get_current_user,
    get_organization_membership,
    get_workspace_context,
    require_workspace_roles
)

from app.repositories.workspace_repository import (
    WorkspaceRepository
)

from app.schemas.workspace import (
    WorkspaceCreateRequest,
    WorkspaceUpdateRequest
)


router = APIRouter(
    prefix="/workspaces",
    tags=["Workspaces"]
)

workspace_repo = WorkspaceRepository()


@router.post(
    "/organizations/{organization_id}",
    status_code=status.HTTP_201_CREATED
)
async def create_workspace(
    organization_id: str,
    data: WorkspaceCreateRequest,
    context=Depends(
        get_organization_membership
    )
):

    if context["membership"]["role"] not in ("owner", "admin"):
        raise HTTPException(
            status_code=403,
            detail="Only owners and admins can create workspaces"
        )

    try:
        workspace = await workspace_repo.create(
            organization_id=ObjectId(organization_id),
            name=data.name,
            description=data.description,
            created_by=context["user"]["_id"]
        )

        return {
            "id": str(workspace["_id"]),
            "organization_id": organization_id,
            "name": workspace["name"],
            "description": workspace["description"],
            "created_by": str(workspace["created_by"]),
            "created_at": workspace["created_at"]
        }

    except Exception as exc:
        # The unique normalized-name index can reject duplicates.
        from pymongo.errors import DuplicateKeyError

        if isinstance(exc, DuplicateKeyError):
            raise HTTPException(
                status_code=409,
                detail="Workspace name already exists"
            )

        raise


@router.get("/organizations/{organization_id}")
async def list_workspaces(
    organization_id: str,
    context=Depends(get_organization_membership)
):

    workspaces = await workspace_repo.list_for_organization(
        organization_id
    )

    return [
        {
            "id": str(item["_id"]),
            "organization_id": organization_id,
            "name": item["name"],
            "description": item.get("description"),
            "created_by": str(item["created_by"]),
            "created_at": item["created_at"]
        }
        for item in workspaces
    ]


@router.get("/{workspace_id}")
async def get_workspace(
    context=Depends(get_workspace_context)
):

    workspace = context["workspace"]

    return {
        "id": str(workspace["_id"]),
        "organization_id": str(workspace["organization_id"]),
        "name": workspace["name"],
        "description": workspace.get("description"),
        "created_by": str(workspace["created_by"]),
        "created_at": workspace["created_at"]
    }


@router.patch("/{workspace_id}")
async def update_workspace(
    data: WorkspaceUpdateRequest,
    context=Depends(
        require_workspace_roles("owner", "admin")
    )
):

    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No changes supplied"
        )

    updated = await workspace_repo.update(
        workspace_id=str(context["workspace"]["_id"]),
        organization_id=str(context["organization_id"]),
        updates=updates
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found"
        )

    return {"message": "Workspace updated successfully"}