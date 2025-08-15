import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import get_db, Base
from app.core.auth import get_current_user
from app.models.user import User, Plan

# Use an in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """
    Fixture to provide a test database session.
    Creates all tables before the test and drops them after.
    """
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def mock_user(db_session):
    """Fixture to create a mock user in the test database."""
    user = User(id="test_user_123", email="test@example.com", plan=Plan.FREE)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def override_get_db():
    """Dependency override for get_db."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

def override_get_current_user():
    """Dependency override for get_current_user."""
    # In a real test suite, you might want to get this from the mock_user fixture
    # But for simplicity, we create it here.
    # This user is not in the DB unless the mock_user fixture is also used.
    return User(id="test_user_123", email="test@example.com", plan=Plan.FREE)


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


@pytest.fixture(scope="module")
def test_client():
    """
    Fixture to provide a FastAPI TestClient.
    """
    with TestClient(app) as client:
        yield client
