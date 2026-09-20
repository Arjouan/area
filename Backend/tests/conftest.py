import hashlib
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy.engine.url import make_url

from app.main import app
from app.core.database import Base, get_db
from app.models.users import User
import os


TEST_DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://area:area@db:5432/area")
# engine = create_engine(
#     TEST_DATABASE_URL,
#     connect_args={"check_same_thread": False},
#     poolclass=StaticPool,
# )
url = make_url(TEST_DATABASE_URL)

if url.drivername.startswith("sqlite"):
    # For SQLite in-memory testing
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
else:
    # For Postgres or any other real DB
    engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def _db_schema():
    # Recreate schema for each test for isolation
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture()
def db_session():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture()
def create_user(db_session):
    def _create_user(email="user@example.com", username="user", password="secret", is_active=True):
        hashed = hashlib.sha256(password.encode()).hexdigest()
        u = User(email=email, username=username, hashed_password=hashed, is_active=is_active)
        db_session.add(u)
        db_session.commit()
        db_session.refresh(u)
        return u
    return _create_user
