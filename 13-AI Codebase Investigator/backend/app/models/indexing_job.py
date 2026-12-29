from sqlalchemy import Column, String, DateTime, Integer, Text, Enum as SAEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import text
from datetime import datetime, timezone
import enum
from app.db.session import Base
class IndexingJobStatus(str, enum.Enum):
    queued = "queued"
    processing = "processing"
    completed = "completed"
    failed = "failed"
class IndexingJob(Base):
    __tablename__ = "indexing_jobs"
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    repository_id = Column(UUID(as_uuid=True), ForeignKey("repositories.id"), nullable=False, index=True)
    status = Column(SAEnum(IndexingJobStatus), nullable=False, default=IndexingJobStatus.queued)
    files_total = Column(Integer, nullable=True)
    files_processed = Column(Integer, nullable=True)
    chunks_created = Column(Integer, nullable=True)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    repository = relationship("Repository", back_populates="indexing_jobs")