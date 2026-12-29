from app.core.security import hash_password
from datetime import datetime, timezone
def test_register_and_login(api_client):
    response = api_client.post(
        "/api/v1/auth/register",
        json={"name": "Test User", "email": "test@example.com", "password": "secret123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["access_token"]
    assert data["token_type"] == "bearer"
    response = api_client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com", "password": "secret123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["access_token"]
def test_register_duplicate_email(api_client):
    api_client.post(
        "/api/v1/auth/register",
        json={"name": "User A", "email": "dup@example.com", "password": "secret123"},
    )
    response = api_client.post(
        "/api/v1/auth/register",
        json={"name": "User B", "email": "dup@example.com", "password": "secret123"},
    )
    assert response.status_code == 400
def test_login_invalid_credentials(api_client):
    response = api_client.post(
        "/api/v1/auth/login",
        json={"email": "missing@example.com", "password": "wrong"},
    )
    assert response.status_code == 401
def test_refresh_token(api_client, registered_user):
    response = api_client.post(
        "/api/v1/auth/refresh",
        headers=registered_user["headers"],
    )
    assert response.status_code == 200
    data = response.json()
    assert data["access_token"]
def test_logout(api_client, registered_user):
    response = api_client.post(
        "/api/v1/auth/logout",
        headers=registered_user["headers"],
    )
    assert response.status_code == 200
def test_forgot_password_returns_accepted(api_client):
    api_client.post(
        "/api/v1/auth/register",
        json={"name": "Reset User", "email": "reset@example.com", "password": "secret123"},
    )
    response = api_client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "reset@example.com"},
    )
    assert response.status_code == 200
    assert response.json()["detail"] == "If an account exists, a reset link was sent."
def test_reset_password_changes_password(api_client):
    from app.models.user import User
    from app.models.password_reset_token import PasswordResetToken
    from app.core.security import hash_password, verify_password
    from uuid import uuid4
    email = f"pwd-{uuid4().hex}@example.com"
    user = User(name="Pwd User", email=email, password_hash=hash_password("oldpass"))
    api_client._db_session.add(user)
    api_client._db_session.commit()
    from datetime import timedelta
    token_value = f"valid-token-{uuid4().hex}"
    token = PasswordResetToken(
        user_id=user.id,
        token=token_value,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
    )
    api_client._db_session.add(token)
    api_client._db_session.commit()
    response = api_client.post(
        "/api/v1/auth/reset-password",
        json={"token": token_value, "new_password": "newpass"},
    )
    assert response.status_code == 200
    assert response.json()["detail"] == "Password has been reset."
    api_client._db_session.expire_all()
    updated = api_client._db_session.get(User, user.id)
    assert verify_password("newpass", updated.password_hash)
def test_reset_password_rejects_invalid_token(api_client):
    response = api_client.post(
        "/api/v1/auth/reset-password",
        json={"token": "bad-token", "new_password": "newpass"},
    )
    assert response.status_code == 400