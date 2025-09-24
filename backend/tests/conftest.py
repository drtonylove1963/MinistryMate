import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database.base import Base, get_db
from app.config import settings

# Use an in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database session for each test."""
    # Create the database tables
    Base.metadata.create_all(bind=engine)

    # Create a new session
    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()
        # Drop the database tables
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with a fresh database session."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def test_church(db_session):
    """Create a test church."""
    from app.models.church import Church

    church = Church(
        name="Test Church",
        subdomain="testchurch",
        description="A test church",
        address="123 Test St",
        city="Test City",
        state="TS",
        postal_code="12345",
        phone="555-0123",
        email="test@church.com",
        max_members=100,
        tenant_id=1
    )

    db_session.add(church)
    db_session.commit()
    db_session.refresh(church)

    return church

@pytest.fixture(scope="function")
def test_user(db_session, test_church):
    """Create a test user."""
    from app.models.user import User, UserRole
    from app.core.security import get_password_hash

    user = User(
        email="test@example.com",
        hashed_password=get_password_hash("testpassword"),
        first_name="Test",
        last_name="User",
        phone="555-0123",
        role=UserRole.CHURCH_ADMIN,
        church_id=test_church.id,
        email_verified=True,
        tenant_id=test_church.id
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user

@pytest.fixture(scope="function")
def test_member(db_session, test_user, test_church):
    """Create a test member."""
    from app.models.member import Member, MemberStatus
    from datetime import date

    member = Member(
        user_id=test_user.id,
        church_id=test_church.id,
        membership_date=date.today(),
        status=MemberStatus.ACTIVE,
        tenant_id=test_church.id
    )

    db_session.add(member)
    db_session.commit()
    db_session.refresh(member)

    return member

@pytest.fixture(scope="function")
def auth_headers(client, test_user):
    """Get authentication headers for a test user."""
    login_data = {
        "email": test_user.email,
        "password": "testpassword",
        "church_id": test_user.church_id
    }

    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == 200

    token_data = response.json()
    return {"Authorization": f"Bearer {token_data['access_token']}"}

@pytest.fixture(scope="function")
def super_admin_headers(client, test_church, db_session):
    """Get authentication headers for a super admin."""
    from app.models.user import User, UserRole
    from app.core.security import get_password_hash

    # Create super admin user
    super_admin = User(
        email="superadmin@example.com",
        hashed_password=get_password_hash("superpassword"),
        first_name="Super",
        last_name="Admin",
        role=UserRole.SUPER_ADMIN,
        church_id=test_church.id,
        email_verified=True,
        tenant_id=test_church.id
    )

    db_session.add(super_admin)
    db_session.commit()
    db_session.refresh(super_admin)

    login_data = {
        "email": super_admin.email,
        "password": "superpassword",
        "church_id": super_admin.church_id
    }

    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == 200

    token_data = response.json()
    return {"Authorization": f"Bearer {token_data['access_token']}"}