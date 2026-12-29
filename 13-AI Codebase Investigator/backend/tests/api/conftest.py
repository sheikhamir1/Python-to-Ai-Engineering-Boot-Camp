import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.db.session import Base
from app.main import create_app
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
def api_engine():
    engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
    Base.metadata.create_all(bind=engine)
    yield engine
@pytest.fixture
def api_client(api_engine):
    from app.db.session import SessionLocal
    connection = api_engine.connect()
    transaction = connection.begin()
    Session = sessionmaker(bind=connection)
    session = Session()
    app = create_app()
    def override_get_db():
        try:
            yield session
        finally:
            pass
    from app.db.session import get_db
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        client._db_session = session
        yield client
    session.close()
    transaction.rollback()
    connection.close()
    app.dependency_overrides.clear()
@pytest.fixture
def registered_user(api_client):
    response = api_client.post(
        "/api/v1/auth/register",
        json={"name": "API User", "email": "api@example.com", "password": "secret123"},
    )
    assert response.status_code == 200
    data = response.json()
    return {"headers": {"Authorization": f"Bearer {data['access_token']}"}, "user": data["user"]}