"""Authentication routes."""
from fastapi import APIRouter, HTTPException, status
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.api.dependencies import CurrentUser, DBSession
from app.core.config import get_settings
from app.core.logging import get_logger
from app.schemas.auth import (
    AuthResponse,
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    UserOut,
)
from app.services.auth_service import AuthError, AuthService

settings = get_settings()
logger = get_logger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])
limiter = Limiter(key_func=get_remote_address)


def _to_auth_response(user, token: str) -> AuthResponse:
    return AuthResponse(
        user=UserOut.model_validate(user),
        access_token=token,
        token_type="bearer",
    )


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: DBSession) -> AuthResponse:
    service = AuthService(db)
    try:
        user = service.register(payload)
    except AuthError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))

    token, _ = service.issue_token(user)
    logger.info("User registered: %s", user.id)
    return _to_auth_response(user, token)


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: DBSession) -> AuthResponse:
    service = AuthService(db)
    try:
        user = service.authenticate(payload.email, payload.password)
    except AuthError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

    token, _ = service.issue_token(user)
    return _to_auth_response(user, token)


@router.post("/logout", response_model=MessageResponse)
def logout(current_user: CurrentUser) -> MessageResponse:
    # JWT is stateless; client discards token. Endpoint exists for API symmetry.
    return MessageResponse(message="Logged out")


@router.get("/me", response_model=UserOut)
def me(current_user: CurrentUser) -> UserOut:
    return UserOut.model_validate(current_user)