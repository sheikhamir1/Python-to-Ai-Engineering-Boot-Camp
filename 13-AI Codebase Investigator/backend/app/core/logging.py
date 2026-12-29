import logging
import json
import sys
import time
import uuid
from typing import Any
from contextvars import ContextVar
from app.core.config import settings
request_id_var: ContextVar[str] = ContextVar("request_id", default="-")
class StructuredFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_entry: dict[str, Any] = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": request_id_var.get("-"),
        }
        for key in ("user_id", "project_id", "endpoint", "duration", "status", "error", "retrieval_count", "selected_chunks", "model", "latency", "token_usage"):
            value = getattr(record, key, None)
            if value is not None:
                log_entry[key] = value
        if record.exc_info and record.exc_info[0]:
            log_entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_entry, default=str)
class RequestIDMiddleware:
    """Pure-ASGI middleware that assigns a request id per HTTP request."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            new_request_id()
        return await self.app(scope, receive, send)


def get_request_id() -> str:
    return request_id_var.get("-")
def set_request_id(value: str) -> None:
    request_id_var.set(value)
def new_request_id() -> str:
    value = str(uuid.uuid4())
    request_id_var.set(value)
    return value
def setup_logging() -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(StructuredFormatter())
    root = logging.getLogger()
    root.setLevel(logging.INFO if settings.APP_ENV == "production" else logging.DEBUG)
    root.handlers = [handler]
def log_event(
    logger: logging.Logger,
    level: int,
    message: str,
    user_id: str | None = None,
    project_id: str | None = None,
    endpoint: str | None = None,
    duration: float | None = None,
    status: str | None = None,
    error: str | None = None,
    retrieval_count: int | None = None,
    selected_chunks: int | None = None,
    model: str | None = None,
    latency: float | None = None,
    token_usage: dict | None = None,
    **extra: Any,
) -> None:
    logger.log(
        level,
        message,
        extra={
            "user_id": user_id,
            "project_id": project_id,
            "endpoint": endpoint,
            "duration": duration,
            "status": status,
            "error": error,
            "retrieval_count": retrieval_count,
            "selected_chunks": selected_chunks,
            "model": model,
            "latency": latency,
            "token_usage": token_usage,
            **extra,
        },
    )