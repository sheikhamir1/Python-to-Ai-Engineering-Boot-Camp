from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exception_handlers import register_exception_handlers
from app.core.logging import RequestIDMiddleware, setup_logging
from app.core.rate_limiter import RateLimiterMiddleware


def create_app() -> FastAPI:
    setup_logging()
    application = FastAPI(
        title="AI Codebase Investigator",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    application.add_middleware(RateLimiterMiddleware)
    application.add_middleware(RequestIDMiddleware)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.BACKEND_CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["*"],
    )

    register_exception_handlers(application)
    application.include_router(api_router, prefix="/api/v1")

    @application.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @application.on_event("startup")
    def on_startup() -> None:
        print(f"[APP] FastAPI startup complete. CORS origins: {settings.BACKEND_CORS_ORIGINS}")

    return application


app = create_app()
