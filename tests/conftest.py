import os

import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["JWT_SECRET_KEY"] = "test-secret-key"
os.environ["SEED_ADMIN"] = "false"

from datetime import date  # noqa: E402
from uuid import uuid4  # noqa: E402

from sqlalchemy.orm import sessionmaker  # noqa: E402

from infrastructure.database import Base, engine, init_db  # noqa: E402
from infrastructure.repositories import SQLAlchemyUsuarioRepository  # noqa: E402
from infrastructure.security import hash_password  # noqa: E402
from domain.entities import Usuario  # noqa: E402
from api.main import app  # noqa: E402
from api.dependencies import get_db  # noqa: E402

TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture()
def db_session():
    init_db()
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
def admin_user(db_session):
    usuario = Usuario(
        id=uuid4(),
        nombre="Admin",
        apellido="Sindicato",
        nickname="admin",
        email="admin@test.com",
        password_hash=hash_password("admin123"),
        fecha_ingreso=date.today(),
        es_admin=True,
    )
    SQLAlchemyUsuarioRepository(db_session).save(usuario)
    db_session.commit()
    return usuario


@pytest.fixture()
def admin_headers(client, admin_user):
    resp = client.post(
        "/api/auth/login",
        json={"email": admin_user.email, "password": "admin123"},
    )
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _register(client, data: dict) -> dict:
    resp = client.post(
        "/api/auth/register",
        json={**data, "password": data.get("password", "secreto123")},
    )
    assert resp.status_code == 201
    return resp.json()


@pytest.fixture()
def jugadores(client):
    usuarios = []
    for data in [
        {"nombre": "Juan", "apellido": "Pérez", "nickname": "juanp", "email": "juan@test.com"},
        {"nombre": "Nico", "apellido": "Gómez", "nickname": "nicog", "email": "nico@test.com"},
        {"nombre": "Fede", "apellido": "López", "nickname": "fedel", "email": "fede@test.com"},
    ]:
        usuarios.append(_register(client, data)["usuario"])
    return usuarios


@pytest.fixture()
def user_headers(client, jugadores):
    resp = client.post(
        "/api/auth/login",
        json={"email": "juan@test.com", "password": "secreto123"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def nico_headers(client):
    resp = client.post(
        "/api/auth/login",
        json={"email": "nico@test.com", "password": "secreto123"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
