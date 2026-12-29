import pytest

from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models  # noqa: F401  (rejestruje tabele w Base)
from app.database import Base, get_db
from app.main import app


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)


@pytest.fixture
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def register_and_login(client):
    def _register_and_login(email: str, password: str = "testowe-haslo-123") -> dict:
        created = client.post("/users", json={"email": email, "password": password})
        assert created.status_code == 201

        logged_in = client.post(
            "/auth/login", data={"username": email, "password": password}
        )
        assert logged_in.status_code == 200

        token = logged_in.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _register_and_login


@pytest.fixture
def frozen_today(monkeypatch):
    today = date(2027, 2, 15)
    monkeypatch.setattr("app.routers.subscriptions.today_utc", lambda: today)
    return today
