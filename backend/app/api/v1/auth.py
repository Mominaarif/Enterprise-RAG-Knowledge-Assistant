from fastapi import APIRouter, HTTPException, status

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    AuthResponse,
    UserResponse,
    OrganizationResponse
)

from app.services.auth_service import AuthService

from app.core.config import settings

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

auth_service = AuthService()


def build_auth_response(result: dict) -> dict:

    user = result["user"]
    organization = result["organization"]

    return {
        "access_token": result["access_token"],
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,        
        "user": {
            "id": str(user["_id"]),
            "full_name": user["full_name"],
            "email": user["email"],
            "is_active": user["is_active"]
        },
        "organization": {
            "id": str(organization["_id"]),
            "name": organization["name"],
            "role": result["role"]
        }
    }


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED
)
async def register(data: RegisterRequest):

    try:
        result = await auth_service.register(
            full_name=data.full_name,
            email=str(data.email),
            password=data.password,
            organization_name=data.organization_name
        )

        return build_auth_response(result)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc)
        )


@router.post(
    "/login",
    response_model=AuthResponse
)
async def login(data: LoginRequest):

    try:
        result = await auth_service.login(
            email=str(data.email),
            password=data.password
        )

        return build_auth_response(result)

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )