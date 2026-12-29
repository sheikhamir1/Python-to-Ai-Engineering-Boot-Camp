"""Health check endpoint."""
from fastapi import APIRouter
from sqlalchemy import text

from app.api.dependencies import DBSession

router = APIRouter(tags=["health"])


@router.get("/health")
def health(db: DBSession) -> dict:
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False
    return {"status": "ok", "database": db_ok}