from sqlalchemy import Column, String, DateTime, Text, Integer, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import text
from datetime import datetime, timezone
from pgvector.sqlalchemy import Vector
from app.db.session import Base
from app.models.message_source import MessageSource  # noqa: F401
class CodeChunk(Base):
    __tablename__ = "code_chunks"
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    file_id = Column(UUID(as_uuid=True), ForeignKey("files.id"), nullable=False, index=True)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(1536), nullable=True)
    language = Column(String(255), nullable=False, default="")
    symbol_name = Column(String(255))
    symbol_type = Column(String(255))
    start_line = Column(Integer, nullable=False)
    end_line = Column(Integer, nullable=False)
    chunk_metadata = Column("metadata", JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    file = relationship("File", back_populates="code_chunks")
    message_sources = relationship("MessageSource", back_populates="chunk")