"""Tests de integración API + reglas de negocio end-to-end."""

from domain.enums import TipoFinalizacion


def test_crear_torneo_genera_publicacion(client, admin_headers, user_headers):
    resp = client.post(
        "/api/torneos",
        json={"fecha": "2026-01-05", "lugar": "Casa de Nico", "buy_in": 2000},
        headers=admin_headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["torneo"]["estado"] == "programado"
    assert data["publicacion"]["torneo_id"] == data["torneo"]["id"]

    pub = client.get(
        f"/api/publicaciones/torneo/{data['torneo']['id']}",
        headers=user_headers,
    )
    assert pub.status_code == 200
    assert pub.json()["id"] == data["publicacion"]["id"]


def test_flujo_torneo_ganador_unico_con_estrella(client, jugadores, admin_headers, user_headers):
    juan, nico, fede = jugadores

    torneo_resp = client.post(
        "/api/torneos",
        json={"fecha": "2026-01-05", "lugar": "Casa de Nico", "buy_in": 2000},
        headers=admin_headers,
    )
    torneo_id = torneo_resp.json()["torneo"]["id"]

    for jugador in [juan, nico, fede]:
        resp = client.post(
            f"/api/torneos/{torneo_id}/participantes",
            json={"jugador_id": jugador["id"]},
            headers=admin_headers,
        )
        assert resp.status_code == 200

    client.post(f"/api/torneos/{torneo_id}/iniciar", headers=admin_headers)

    client.post(
        f"/api/torneos/{torneo_id}/kills",
        json={"killer_id": juan["id"], "victima_id": fede["id"]},
        headers=admin_headers,
    )
    client.post(
        f"/api/torneos/{torneo_id}/kills",
        json={"killer_id": juan["id"], "victima_id": nico["id"]},
        headers=admin_headers,
    )

    finalizar = client.post(
        f"/api/torneos/{torneo_id}/finalizar",
        json={
            "tipo": TipoFinalizacion.GANADOR_UNICO.value,
            "ganador_id": juan["id"],
            "resultados": [
                {"jugador_id": juan["id"], "posicion_final": 1, "premio_obtenido": 6000},
                {"jugador_id": nico["id"], "posicion_final": 2, "premio_obtenido": 0},
                {"jugador_id": fede["id"], "posicion_final": 3, "premio_obtenido": 0},
            ],
        },
        headers=admin_headers,
    )
    assert finalizar.status_code == 200
    assert finalizar.json()["estado"] == "finalizado"

    stats = client.get(
        f"/api/estadisticas/jugadores/{juan['id']}",
        headers=user_headers,
    )
    assert stats.status_code == 200
    assert stats.json()["estrellas"] == 1
    assert stats.json()["kills_totales"] == 2


def test_deal_no_otorga_estrella(client, jugadores, admin_headers, user_headers):
    juan, nico, _ = jugadores

    torneo_resp = client.post(
        "/api/torneos",
        json={"fecha": "2026-01-12", "lugar": "Casa de Nico", "buy_in": 2000},
        headers=admin_headers,
    )
    torneo_id = torneo_resp.json()["torneo"]["id"]

    for jugador in [juan, nico]:
        client.post(
            f"/api/torneos/{torneo_id}/participantes",
            json={"jugador_id": jugador["id"]},
            headers=admin_headers,
        )

    client.post(
        f"/api/torneos/{torneo_id}/finalizar",
        json={
            "tipo": TipoFinalizacion.DEAL.value,
            "resultados": [
                {"jugador_id": juan["id"], "posicion_final": 1, "premio_obtenido": 3000},
                {"jugador_id": nico["id"], "posicion_final": 2, "premio_obtenido": 3000},
            ],
        },
        headers=admin_headers,
    )

    stats_juan = client.get(
        f"/api/estadisticas/jugadores/{juan['id']}",
        headers=user_headers,
    ).json()
    assert stats_juan["estrellas"] == 0
    assert stats_juan["earnings"] == 3000


def test_rechaza_participacion_duplicada(client, jugadores, admin_headers):
    juan = jugadores[0]
    torneo_id = client.post(
        "/api/torneos",
        json={"fecha": "2026-02-01", "lugar": "Test", "buy_in": 1000},
        headers=admin_headers,
    ).json()["torneo"]["id"]

    client.post(
        f"/api/torneos/{torneo_id}/participantes",
        json={"jugador_id": juan["id"]},
        headers=admin_headers,
    )
    dup = client.post(
        f"/api/torneos/{torneo_id}/participantes",
        json={"jugador_id": juan["id"]},
        headers=admin_headers,
    )
    assert dup.status_code == 422


def test_ganador_unico_sin_ganador_id_rechazado(client, jugadores, admin_headers):
    juan = jugadores[0]
    torneo_id = client.post(
        "/api/torneos",
        json={"fecha": "2026-02-08", "lugar": "Test", "buy_in": 1000},
        headers=admin_headers,
    ).json()["torneo"]["id"]

    client.post(
        f"/api/torneos/{torneo_id}/participantes",
        json={"jugador_id": juan["id"]},
        headers=admin_headers,
    )
    resp = client.post(
        f"/api/torneos/{torneo_id}/finalizar",
        json={
            "tipo": TipoFinalizacion.GANADOR_UNICO.value,
            "resultados": [
                {"jugador_id": juan["id"], "posicion_final": 1, "premio_obtenido": 4000},
            ],
        },
        headers=admin_headers,
    )
    assert resp.status_code == 422


def test_racha_se_corta_con_deal(client, jugadores, admin_headers, user_headers):
    juan, nico, _ = jugadores

    def crear_y_finalizar(fecha, tipo, ganador_id, resultados):
        tid = client.post(
            "/api/torneos",
            json={"fecha": fecha, "lugar": "Test", "buy_in": 2000},
            headers=admin_headers,
        ).json()["torneo"]["id"]
        for r in resultados:
            client.post(
                f"/api/torneos/{tid}/participantes",
                json={"jugador_id": r["jugador_id"]},
                headers=admin_headers,
            )
        body = {"tipo": tipo, "resultados": resultados}
        if ganador_id:
            body["ganador_id"] = ganador_id
        client.post(f"/api/torneos/{tid}/finalizar", json=body, headers=admin_headers)

    crear_y_finalizar(
        "2026-01-05",
        TipoFinalizacion.GANADOR_UNICO.value,
        juan["id"],
        [
            {"jugador_id": juan["id"], "posicion_final": 1, "premio_obtenido": 6000},
            {"jugador_id": nico["id"], "posicion_final": 2, "premio_obtenido": 0},
        ],
    )
    crear_y_finalizar(
        "2026-01-12",
        TipoFinalizacion.DEAL.value,
        None,
        [
            {"jugador_id": juan["id"], "posicion_final": 1, "premio_obtenido": 3000},
            {"jugador_id": nico["id"], "posicion_final": 2, "premio_obtenido": 3000},
        ],
    )
    crear_y_finalizar(
        "2026-01-19",
        TipoFinalizacion.GANADOR_UNICO.value,
        juan["id"],
        [
            {"jugador_id": juan["id"], "posicion_final": 1, "premio_obtenido": 4000},
        ],
    )

    stats = client.get(
        f"/api/estadisticas/jugadores/{juan['id']}",
        headers=user_headers,
    ).json()
    assert stats["estrellas"] == 2
    assert stats["mejor_racha"] == 1


def test_head_to_head_y_ranking(client, jugadores, admin_headers, user_headers):
    juan, nico, fede = jugadores

    torneo_id = client.post(
        "/api/torneos",
        json={"fecha": "2026-03-01", "lugar": "Test", "buy_in": 2000},
        headers=admin_headers,
    ).json()["torneo"]["id"]

    for jugador in [juan, nico, fede]:
        client.post(
            f"/api/torneos/{torneo_id}/participantes",
            json={"jugador_id": jugador["id"]},
            headers=admin_headers,
        )

    client.post(
        f"/api/torneos/{torneo_id}/kills",
        json={"killer_id": juan["id"], "victima_id": nico["id"]},
        headers=admin_headers,
    )
    client.post(
        f"/api/torneos/{torneo_id}/finalizar",
        json={
            "tipo": TipoFinalizacion.GANADOR_UNICO.value,
            "ganador_id": juan["id"],
            "resultados": [
                {"jugador_id": juan["id"], "posicion_final": 1, "premio_obtenido": 6000},
                {"jugador_id": nico["id"], "posicion_final": 2},
                {"jugador_id": fede["id"], "posicion_final": 3},
            ],
        },
        headers=admin_headers,
    )

    h2h = client.get(
        f"/api/estadisticas/head-to-head/{juan['id']}/{nico['id']}",
        headers=user_headers,
    )
    assert h2h.status_code == 200
    assert h2h.json()["kills_a_sobre_b"] == 1

    ranking = client.get("/api/estadisticas/rankings/estrellas", headers=user_headers)
    assert ranking.status_code == 200
    assert ranking.json()[0]["jugador_id"] == juan["id"]


def test_logros(client, jugadores, admin_headers, user_headers):
    juan, nico, _ = jugadores
    torneo_id = client.post(
        "/api/torneos",
        json={"fecha": "2026-04-01", "lugar": "Test", "buy_in": 2000},
        headers=admin_headers,
    ).json()["torneo"]["id"]

    for jugador in [juan, nico]:
        client.post(
            f"/api/torneos/{torneo_id}/participantes",
            json={"jugador_id": jugador["id"]},
            headers=admin_headers,
        )
    client.post(
        f"/api/torneos/{torneo_id}/kills",
        json={"killer_id": juan["id"], "victima_id": nico["id"]},
        headers=admin_headers,
    )
    client.post(
        f"/api/torneos/{torneo_id}/finalizar",
        json={
            "tipo": TipoFinalizacion.GANADOR_UNICO.value,
            "ganador_id": juan["id"],
            "resultados": [
                {"jugador_id": juan["id"], "posicion_final": 1, "premio_obtenido": 4000},
                {"jugador_id": nico["id"], "posicion_final": 2},
            ],
        },
        headers=admin_headers,
    )

    logros = client.get(
        f"/api/estadisticas/jugadores/{juan['id']}/logros",
        headers=user_headers,
    )
    assert logros.status_code == 200
    codigos = [l["codigo"] for l in logros.json()]
    assert "primer_torneo" in codigos
    assert "primera_kill" in codigos
    assert "primera_estrella" in codigos


def test_social_comentarios_y_reacciones(client, jugadores, admin_headers, user_headers, nico_headers):
    pub_id = client.post(
        "/api/torneos",
        json={"fecha": "2026-05-01", "lugar": "Test", "buy_in": 1000},
        headers=admin_headers,
    ).json()["publicacion"]["id"]

    comentario = client.post(
        f"/api/publicaciones/{pub_id}/comentarios",
        json={"contenido": "Gran torneo!"},
        headers=user_headers,
    )
    assert comentario.status_code == 201

    reaccion = client.post(
        "/api/publicaciones/reacciones",
        json={
            "tipo": "🔥",
            "objeto_tipo": "publicacion",
            "objeto_id": pub_id,
        },
        headers=nico_headers,
    )
    assert reaccion.status_code == 201

    detalle = client.get(f"/api/publicaciones/{pub_id}", headers=user_headers).json()
    assert len(detalle["comentarios"]) == 1
    assert len(detalle["reacciones"]) == 1


def test_kill_invalida(client, jugadores, admin_headers):
    juan = jugadores[0]
    torneo_id = client.post(
        "/api/torneos",
        json={"fecha": "2026-06-01", "lugar": "Test", "buy_in": 1000},
        headers=admin_headers,
    ).json()["torneo"]["id"]

    client.post(
        f"/api/torneos/{torneo_id}/participantes",
        json={"jugador_id": juan["id"]},
        headers=admin_headers,
    )
    resp = client.post(
        f"/api/torneos/{torneo_id}/kills",
        json={"killer_id": juan["id"], "victima_id": juan["id"]},
        headers=admin_headers,
    )
    assert resp.status_code == 422
