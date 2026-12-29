from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_ENV: str = "development"
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/codebase_investigator"
    JWT_SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    # Provider: "gemini" (default) or "openai"
    LLM_PROVIDER: str = "gemini"
    LLM_MODEL: str = "gpt-4o"
    GEMINI_LLM_MODEL: str = "gemini-3.5-flash-lite"
    # Provider: "gemini" (default) or "openai"
    EMBEDDING_PROVIDER: str = "gemini"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"
    EMBEDDING_DIMENSIONS: int = 1536

    MAX_FILE_SIZE: int = 1_048_576
    REPOSITORY_WORKSPACE: str = "../repositories"

    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:3001", "http://localhost:5173", "http://localhost:8501"]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def _split_cors_origins(cls, value):
        """Accept a comma-separated string in addition to a JSON list so a
        malformed .env entry cannot crash the whole application at import."""
        if isinstance(value, str):
            stripped = value.strip()
            if stripped.startswith("["):
                return value  # let pydantic parse the JSON form
            return [origin.strip() for origin in stripped.split(",") if origin.strip()]
        return value


settings = Settings()
