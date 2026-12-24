from pydantic import BaseModel, EmailStr, Field, ConfigDict


class RegisterRequest(BaseModel):

    full_name: str = Field(min_length=2, max_length=100)

    email: EmailStr

    password: str = Field(min_length=12, max_length=128)

    organization_name: str = Field(
        min_length=2,
        max_length=120
    )


class LoginRequest(BaseModel):

    email: EmailStr

    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):

    id: str
    full_name: str
    email: EmailStr
    is_active: bool


class OrganizationResponse(BaseModel):

    id: str
    name: str
    role: str


class AuthResponse(BaseModel):

    access_token: str
    token_type: str = "bearer"
    expires_in: int

    user: UserResponse
    organization: OrganizationResponse


class CurrentUserResponse(BaseModel):

    id: str
    full_name: str
    email: EmailStr