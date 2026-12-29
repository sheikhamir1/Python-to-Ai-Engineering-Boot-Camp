import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.db.session import Base
from app.models.user import User  # noqa: F401
from app.models.project import Project  # noqa: F401
from app.models.repository import Repository  # noqa: F401
from app.models.file import File  # noqa: F401
from app.models.code_chunk import CodeChunk  # noqa: F401
from app.models.conversation import Conversation  # noqa: F401
from app.models.message import Message  # noqa: F401
from app.models.message_source import MessageSource  # noqa: F401
from app.models.indexing_job import IndexingJob  # noqa: F401
@pytest.fixture(scope="session")
def db_engine():
    engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
    Base.metadata.create_all(bind=engine)
    yield engine
@pytest.fixture
def db_session(db_engine):
    connection = db_engine.connect()
    transaction = connection.begin()
    Session = sessionmaker(bind=connection)
    session = Session()
    yield session
    session.close()
    transaction.rollback()
    connection.close()