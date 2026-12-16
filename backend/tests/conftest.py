import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app
from app.seed import seed_users


@pytest.fixture
def make_client():
    """Factory: make_client("alice") -> a TestClient signed in as alice. All share one DB."""
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine, expire_on_commit=False)
    with TestSession() as s:
        seed_users(s)

    def override():
        with TestSession() as s:
            yield s

    app.dependency_overrides[get_db] = override

    def factory(username: str | None = None) -> TestClient:
        c = TestClient(app)
        if username:
            assert c.post("/api/login", json={"username": username}).status_code == 200
        return c

    yield factory
    app.dependency_overrides.clear()


@pytest.fixture
def alice(make_client):
    return make_client("alice")
