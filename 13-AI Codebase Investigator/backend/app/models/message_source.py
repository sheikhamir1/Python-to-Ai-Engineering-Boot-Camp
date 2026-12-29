from sqlalchemy import Column, String, DateTime, Integer, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import text
from datetime import datetime, timezone
from app.db.session import Base
class MessageSource(Base):
    __tablename__ = "message_sources"
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    message_id = Column(UUID(as_uuid=True), ForeignKey("messages.id"), nullable=False, index=True)
    chunk_id = Column(UUID(as_uuid=True), ForeignKey("code_chunks.id"), nullable=True)
    file_path = Column(String(2000), nullable=False)
    start_line = Column(Integer, nullable=False)
    end_line = Column(Integer, nullable=False)
    relevance_score = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    message = relationship("Message", back_populates="sources")
    chunk = relationship("CodeChunk", back_populates="message_sources")