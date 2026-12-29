from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from app.core.exceptions import AppError, NotFoundError
from app.core.exception_handlers import register_exception_handlers
def test_app_error_returns_consistent_format():
    application = FastAPI()
    register_exception_handlers(application)
    @application.get("/not-found")
    def raise_not_found():
        raise NotFoundError("PROJECT_NOT_FOUND", "Project was not found.")
    client = TestClient(application)
    response = client.get("/not-found")
    assert response.status_code == 404
    body = response.json()
    assert body == {"error": {"code": "PROJECT_NOT_FOUND", "message": "Project was not found."}}
def test_http_exception_returns_consistent_format():
    application = FastAPI()
    register_exception_handlers(application)
    @application.get("/unauthorized")
    def raise_unauthorized():
        raise HTTPException(status_code=401, detail="Invalid token.")
    client = TestClient(application)
    response = client.get("/unauthorized")
    assert response.status_code == 401
    body = response.json()
    assert body == {"error": {"code": "HTTPEXCEPTION", "message": "Invalid token."}}