import os

import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from infrastructure.database import Base, engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from api.main import app  # noqa: E402
from api.dependencies import get_db  # noqa: E402

TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture()
def db_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
            db_session.commit()
        except Exception:
            db_session.rollback()
            raise

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def jugadores(client):
    usuarios = []
    for data in [
        {"nombre": "Juan", "apellido": "Pérez", "nickname": "juanp", "email": "juan@test.com"},
        {"nombre": "Nico", "apellido": "Gómez", "nickname": "nicog", "email": "nico@test.com"},
        {"nombre": "Fede", "apellido": "López", "nickname": "fedel", "email": "fede@test.com"},
    ]:
        resp = client.post(
            "/api/usuarios",
            json={**data, "password_hash": "hash"},
        )
        assert resp.status_code == 201
        usuarios.append(resp.json())
    return usuarios
