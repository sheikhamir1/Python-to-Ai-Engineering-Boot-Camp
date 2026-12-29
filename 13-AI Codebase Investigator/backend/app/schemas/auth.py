from pydantic import BaseModel
from app.schemas.user import UserRead
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead
class RegisterResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead
class ForgotPasswordRequest(BaseModel):
    email: str
class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str