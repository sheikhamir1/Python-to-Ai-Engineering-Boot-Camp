from sqlalchemy import Column, String, DateTime, Enum as SAEnum, ForeignKey, Integer, TypeDecorator, text as sa_text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import text
from datetime import datetime, timezone
from pydantic import HttpUrl
import enum
from app.db.session import Base


class HttpUrlType(TypeDecorator):
    impl = String(1000)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        return str(value)


class RepositoryStatus(str, enum.Enum):
    connected = "connected"
    indexing = "indexing"
    indexed = "indexed"
    failed = "failed"


class Repository(Base):
    __tablename__ = "repositories"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False, unique=True, index=True)
    url = Column(HttpUrlType(), nullable=False)
    branch = Column(String(255), nullable=False, default="main")
    commit_hash = Column(String(255))
    language = Column(String(255))
    status = Column(SAEnum(RepositoryStatus), nullable=False, default=RepositoryStatus.connected)
    index_progress = Column(Integer, nullable=False, default=0, server_default=sa_text("0"))
    last_indexed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    project = relationship("Project", uselist=False, foreign_keys="[Repository.project_id]")
    files = relationship("File", back_populates="repository", cascade="all, delete-orphan")
    indexing_jobs = relationship("IndexingJob", back_populates="repository", cascade="all, delete-orphan")
