from pydantic import BaseModel, Field


class WorkspaceCreateRequest(BaseModel):

    name: str = Field(min_length=2, max_length=100)

    description: str | None = Field(
        default=None,
        max_length=500
    )


class WorkspaceUpdateRequest(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    description: str | None = Field(
        default=None,
        max_length=500
    )


class WorkspaceResponse(BaseModel):

    id: str
    organization_id: str
    name: str
    description: str | None
    created_by: str
    created_at: str