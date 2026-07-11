"""Tests de autenticación JWT."""

def test_register_y_login(client):
    reg = client.post(
        "/api/auth/register",
        json={
            "nombre": "Ana",
            "apellido": "Ruiz",
            "nickname": "anar",
            "email": "ana@test.com",
            "password": "mi-clave-segura",
        },
    )
    assert reg.status_code == 201
    assert "access_token" in reg.json()
    assert reg.json()["usuario"]["email"] == "ana@test.com"
    assert reg.json()["usuario"]["es_admin"] is False

    login = client.post(
        "/api/auth/login",
        json={"email": "ana@test.com", "password": "mi-clave-segura"},
    )
    assert login.status_code == 200
    assert login.json()["token_type"] == "bearer"


def test_login_credenciales_invalidas(client):
    resp = client.post(
        "/api/auth/login",
        json={"email": "noexiste@test.com", "password": "wrong"},
    )
    assert resp.status_code == 401


def test_endpoint_protegido_sin_token(client):
    resp = client.get("/api/torneos")
    assert resp.status_code == 401


def test_me_con_token(client, user_headers):
    resp = client.get("/api/auth/me", headers=user_headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "juan@test.com"


def test_usuario_no_admin_no_puede_crear_torneo(client, user_headers):
    resp = client.post(
        "/api/torneos",
        json={"fecha": "2026-07-01", "lugar": "Test", "buy_in": 1000},
        headers=user_headers,
    )
    assert resp.status_code == 403


def test_admin_puede_crear_torneo(client, admin_headers):
    resp = client.post(
        "/api/torneos",
        json={"fecha": "2026-07-01", "lugar": "Test", "buy_in": 1000},
        headers=admin_headers,
    )
    assert resp.status_code == 201
