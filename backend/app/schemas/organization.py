from pydantic import BaseModel, Field


class OrganizationCreateRequest(BaseModel):

    name: str = Field(min_length=2, max_length=120)


class OrganizationUpdateRequest(BaseModel):

    name: str = Field(min_length=2, max_length=120)


class OrganizationResponse(BaseModel):

    id: str
    name: str
    owner_id: str
    created_at: str


class MembershipResponse(BaseModel):

    id: str
    organization_id: str
    user_id: str
    role: str