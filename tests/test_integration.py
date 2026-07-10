"""Tests de integración API + reglas de negocio end-to-end."""

from domain.enums import TipoFinalizacion


def test_crear_torneo_genera_publicacion(client):
    resp = client.post(
        "/api/torneos",
        json={"fecha": "2026-01-05", "lugar": "Casa de Nico", "buy_in": 2000},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["torneo"]["estado"] == "programado"
    assert data["publicacion"]["torneo_id"] == data["torneo"]["id"]

    pub = client.get(f"/api/publicaciones/torneo/{data['torneo']['id']}")
    assert pub.status_code == 200
    assert pub.json()["id"] == data["publicacion"]["id"]


def test_flujo_torneo_ganador_unico_con_estrella(client, jugadores):
    juan, nico, fede = jugadores

    torneo_resp = client.post(
        "/api/torneos",
        json={"fecha": "2026-01-05", "lugar": "Casa de Nico", "buy_in": 2000},
    )
    torneo_id = torneo_resp.json()["torneo"]["id"]

    for jugador in [juan, nico, fede]:
        resp = client.post(
            f"/api/torneos/{torneo_id}/participantes",
            json={"jugador_id": jugador["id"]},
        )
        assert resp.status_code == 200

    client.post(
        f"/api/torneos/{torneo_id}/iniciar",
    )

    client.post(
        f"/api/torneos/{torneo_id}/kills",
        json={"killer_id": juan["id"], "victima_id": fede["id"]},
    )
    client.post(
        f"/api/torneos/{torneo_id}/kills",
        json={"killer_id": juan["id"], "victima_id": nico["id"]},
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
    )
    assert finalizar.status_code == 200
    assert finalizar.json()["estado"] == "finalizado"

    stats = client.get(f"/api/estadisticas/jugadores/{juan['id']}")
    assert stats.status_code == 200
    assert stats.json()["estrellas"] == 1
    assert stats.json()["kills_totales"] == 2


def test_deal_no_otorga_estrella(client, jugadores):
    juan, nico, _ = jugadores

    torneo_resp = client.post(
        "/api/torneos",
        json={"fecha": "2026-01-12", "lugar": "Casa de Nico", "buy_in": 2000},
    )
    torneo_id = torneo_resp.json()["torneo"]["id"]

    for jugador in [juan, nico]:
        client.post(
            f"/api/torneos/{torneo_id}/participantes",
            json={"jugador_id": jugador["id"]},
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
    )

    stats_juan = client.get(f"/api/estadisticas/jugadores/{juan['id']}").json()
    assert stats_juan["estrellas"] == 0
    assert stats_juan["earnings"] == 3000


def test_rechaza_participacion_duplicada(client, jugadores):
    juan = jugadores[0]
    torneo_id = client.post(
        "/api/torneos",
        json={"fecha": "2026-02-01", "lugar": "Test", "buy_in": 1000},
    ).json()["torneo"]["id"]

    client.post(f"/api/torneos/{torneo_id}/participantes", json={"jugador_id": juan["id"]})
    dup = client.post(
        f"/api/torneos/{torneo_id}/participantes", json={"jugador_id": juan["id"]}
    )
    assert dup.status_code == 422


def test_ganador_unico_sin_ganador_id_rechazado(client, jugadores):
    juan = jugadores[0]
    torneo_id = client.post(
        "/api/torneos",
        json={"fecha": "2026-02-08", "lugar": "Test", "buy_in": 1000},
    ).json()["torneo"]["id"]

    client.post(f"/api/torneos/{torneo_id}/participantes", json={"jugador_id": juan["id"]})
    resp = client.post(
        f"/api/torneos/{torneo_id}/finalizar",
        json={
            "tipo": TipoFinalizacion.GANADOR_UNICO.value,
            "resultados": [
                {"jugador_id": juan["id"], "posicion_final": 1, "premio_obtenido": 4000},
            ],
        },
    )
    assert resp.status_code == 422


def test_racha_se_corta_con_deal(client, jugadores):
    juan, nico, fede = jugadores

    def crear_y_finalizar(fecha, tipo, ganador_id, resultados):
        tid = client.post(
            "/api/torneos",
            json={"fecha": fecha, "lugar": "Test", "buy_in": 2000},
        ).json()["torneo"]["id"]
        for r in resultados:
            client.post(
                f"/api/torneos/{tid}/participantes",
                json={"jugador_id": r["jugador_id"]},
            )
        body = {"tipo": tipo, "resultados": resultados}
        if ganador_id:
            body["ganador_id"] = ganador_id
        client.post(f"/api/torneos/{tid}/finalizar", json=body)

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

    stats = client.get(f"/api/estadisticas/jugadores/{juan['id']}").json()
    assert stats["estrellas"] == 2
    assert stats["mejor_racha"] == 1


def test_head_to_head_y_ranking(client, jugadores):
    juan, nico, fede = jugadores

    torneo_id = client.post(
        "/api/torneos",
        json={"fecha": "2026-03-01", "lugar": "Test", "buy_in": 2000},
    ).json()["torneo"]["id"]

    for jugador in [juan, nico, fede]:
        client.post(
            f"/api/torneos/{torneo_id}/participantes", json={"jugador_id": jugador["id"]}
        )

    client.post(
        f"/api/torneos/{torneo_id}/kills",
        json={"killer_id": juan["id"], "victima_id": nico["id"]},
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
    )

    h2h = client.get(f"/api/estadisticas/head-to-head/{juan['id']}/{nico['id']}")
    assert h2h.status_code == 200
    assert h2h.json()["kills_a_sobre_b"] == 1

    ranking = client.get("/api/estadisticas/rankings/estrellas")
    assert ranking.status_code == 200
    assert ranking.json()[0]["jugador_id"] == juan["id"]


def test_logros(client, jugadores):
    juan, nico, _ = jugadores
    torneo_id = client.post(
        "/api/torneos",
        json={"fecha": "2026-04-01", "lugar": "Test", "buy_in": 2000},
    ).json()["torneo"]["id"]

    for jugador in [juan, nico]:
        client.post(
            f"/api/torneos/{torneo_id}/participantes", json={"jugador_id": jugador["id"]}
        )
    client.post(
        f"/api/torneos/{torneo_id}/kills",
        json={"killer_id": juan["id"], "victima_id": nico["id"]},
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
    )

    logros = client.get(f"/api/estadisticas/jugadores/{juan['id']}/logros")
    assert logros.status_code == 200
    codigos = [l["codigo"] for l in logros.json()]
    assert "primer_torneo" in codigos
    assert "primera_kill" in codigos
    assert "primera_estrella" in codigos


def test_social_comentarios_y_reacciones(client, jugadores):
    juan, nico, _ = jugadores
    pub_id = client.post(
        "/api/torneos",
        json={"fecha": "2026-05-01", "lugar": "Test", "buy_in": 1000},
    ).json()["publicacion"]["id"]

    comentario = client.post(
        f"/api/publicaciones/{pub_id}/comentarios",
        json={"autor_id": juan["id"], "contenido": "Gran torneo!"},
    )
    assert comentario.status_code == 201

    reaccion = client.post(
        "/api/publicaciones/reacciones",
        json={
            "autor_id": nico["id"],
            "tipo": "🔥",
            "objeto_tipo": "publicacion",
            "objeto_id": pub_id,
        },
    )
    assert reaccion.status_code == 201

    detalle = client.get(f"/api/publicaciones/{pub_id}").json()
    assert len(detalle["comentarios"]) == 1
    assert len(detalle["reacciones"]) == 1


def test_kill_invalida(client, jugadores):
    juan = jugadores[0]
    torneo_id = client.post(
        "/api/torneos",
        json={"fecha": "2026-06-01", "lugar": "Test", "buy_in": 1000},
    ).json()["torneo"]["id"]

    client.post(f"/api/torneos/{torneo_id}/participantes", json={"jugador_id": juan["id"]})
    resp = client.post(
        f"/api/torneos/{torneo_id}/kills",
        json={"killer_id": juan["id"], "victima_id": juan["id"]},
    )
    assert resp.status_code == 422
