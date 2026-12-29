from sqlalchemy import Column, String, BigInteger, DateTime, Enum as SAEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import text
from datetime import datetime, timezone
import enum
from app.db.session import Base
class FileType(str, enum.Enum):
    code = "code"
    documentation = "documentation"
    config = "config"
    other = "other"
class File(Base):
    __tablename__ = "files"
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    repository_id = Column(UUID(as_uuid=True), ForeignKey("repositories.id"), nullable=False, index=True)
    path = Column(String(2000), nullable=False)
    language = Column(String(255))
    size = Column(BigInteger, nullable=False)
    hash = Column(String(255))
    file_type = Column(SAEnum(FileType), nullable=False, default=FileType.other)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    repository = relationship("Repository", back_populates="files")
    code_chunks = relationship("CodeChunk", back_populates="file", cascade="all, delete-orphan")