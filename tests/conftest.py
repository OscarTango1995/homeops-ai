import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models  # noqa: F401 -- ensures all models are registered on Base.metadata
from app.database.base import Base
from app.database.session import get_db
from app.main import app


@pytest.fixture()
def db_engine():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def TestSessionLocal(db_engine):
    return sessionmaker(bind=db_engine, autoflush=False, autocommit=False)


@pytest.fixture()
def db_session(TestSessionLocal):
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def auth_headers(client):
    client.post(
        "/api/v1/auth/register",
        json={"name": "Test User", "email": "test@example.com", "password": "testpass123"},
    )
    login = client.post(
        "/api/v1/auth/login",
        data={"username": "test@example.com", "password": "testpass123"},
    )
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def appliance_id(client, auth_headers):
    home = client.post(
        "/api/v1/homes",
        json={"name": "Test Home", "address": "1 Test St"},
        headers=auth_headers,
    ).json()
    room = client.post(
        f"/api/v1/homes/{home['id']}/rooms", json={"name": "Kitchen"}, headers=auth_headers
    ).json()
    appliance = client.post(
        f"/api/v1/rooms/{room['id']}/appliances",
        json={"name": "Fridge", "brand": "Samsung", "model": "RF28"},
        headers=auth_headers,
    ).json()
    return appliance["id"]
