"""Authentication business logic."""
from typing import Tuple

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.core.security import create_access_token, hash_password, verify_password
from app.db.models.user import User
from app.schemas.auth import RegisterRequest

logger = get_logger(__name__)


class AuthError(Exception):
    """Generic auth failure to avoid leaking which field is wrong."""


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def register(self, payload: RegisterRequest) -> User:
        email = payload.email.lower().strip()
        existing = self.db.query(User).filter(User.email == email).first()
        if existing:
            raise AuthError("An account with this email already exists")

        user = User(
            email=email,
            password_hash=hash_password(payload.password),
        )
        self.db.add(user)
        try:
            self.db.commit()
        except IntegrityError as e:
            self.db.rollback()
            logger.warning("Integrity error during register: %s", e)
            raise AuthError("An account with this email already exists") from e

        self.db.refresh(user)
        return user

    def authenticate(self, email: str, password: str) -> User:
        normalized = email.lower().strip()
        user = self.db.query(User).filter(User.email == normalized).first()
        if not user or not verify_password(password, user.password_hash):
            raise AuthError("Invalid email or password")
        if not user.is_active:
            raise AuthError("Account is disabled")
        return user

       

    @staticmethod
    def issue_token(user: User) -> Tuple[str, str]:
        token = create_access_token(user.id)
        return token, "bearer"

