"""
Smoke test manual (no pytest todavía) para validar que el dominio
compila y que las reglas de negocio críticas se comportan como
describe el spec. Correrlo con: python smoke_test.py
"""

from datetime import date, datetime
from uuid import uuid4

from domain.entities import Participacion, Torneo
from domain.enums import TipoFinalizacion
from domain.exceptions import FinalizacionInvalidaError, JugadorYaParticipaError
from domain.services.estadisticas import calcular_estadisticas
from domain.services.head_to_head import comparar
from domain.services.logros import evaluar_logros
from domain.services.rankings import CriterioRanking, generar_ranking

juan, nico, fede = uuid4(), uuid4(), uuid4()


def nuevo_torneo(fecha: date) -> Torneo:
    return Torneo(id=uuid4(), fecha=fecha, lugar="Casa de Nico", buy_in=2000)


def jugar(torneo: Torneo, jugador_id, posicion, premio=0.0):
    torneo.agregar_participante(
        Participacion(
            id=uuid4(),
            jugador_id=jugador_id,
            torneo_id=torneo.id,
            buy_in_pagado=torneo.buy_in,
            posicion_final=posicion,
            premio_obtenido=premio,
        )
    )


# --- Torneo 1: Juan gana con ganador único ---
t1 = nuevo_torneo(date(2026, 1, 5))
jugar(t1, juan, 1, premio=6000)
jugar(t1, nico, 2)
jugar(t1, fede, 3)
t1.registrar_kill(juan, fede, datetime(2026, 1, 5, 22, 0))
t1.registrar_kill(juan, nico, datetime(2026, 1, 5, 23, 0))
t1.finalizar(TipoFinalizacion.GANADOR_UNICO, ganador_id=juan)

assert t1.obtuvo_estrella(juan) is True
assert t1.obtuvo_estrella(nico) is False
print("OK: estrella solo para ganador único")

# --- Torneo 2: deal/chop, con premio pero SIN estrella ---
t2 = nuevo_torneo(date(2026, 1, 12))
jugar(t2, juan, 1, premio=3000)  # hubo premio por el deal...
jugar(t2, nico, 2, premio=3000)
t2.finalizar(TipoFinalizacion.DEAL)

assert t2.obtuvo_estrella(juan) is False  # ...pero NO hay estrella
print("OK: deal/chop nunca otorga estrella aunque haya premio")

# --- Regla: no se puede participar dos veces en el mismo torneo ---
try:
    jugar(t2, juan, 3)
    raise SystemExit("FALLÓ: debería haber rechazado participación duplicada")
except JugadorYaParticipaError:
    print("OK: rechaza participación duplicada")

# --- Regla: GANADOR_UNICO sin ganador_id es inválido ---
t3 = nuevo_torneo(date(2026, 1, 19))
jugar(t3, juan, 1, premio=4000)
try:
    t3.finalizar(TipoFinalizacion.GANADOR_UNICO)
    raise SystemExit("FALLÓ: debería exigir ganador_id")
except FinalizacionInvalidaError:
    print("OK: exige ganador_id en finalización por ganador único")
t3.finalizar(TipoFinalizacion.GANADOR_UNICO, ganador_id=juan)

# --- Estadísticas agregadas de Juan ---
torneos = [t1, t2, t3]
stats_juan = calcular_estadisticas(juan, torneos)
print(
    f"Juan -> torneos: {stats_juan.torneos_jugados}, estrellas: {stats_juan.estrellas}, "
    f"racha_actual: {stats_juan.racha_actual}, mejor_racha: {stats_juan.mejor_racha}, "
    f"kills: {stats_juan.kills_totales}, ROI: {stats_juan.roi:.2f}"
)
assert stats_juan.estrellas == 2  # t1 y t3, NO t2 (fue deal)
assert stats_juan.mejor_racha == 1  # t2 corta la racha entre t1 y t3
print("OK: racha se corta correctamente en torneos sin estrella")

# --- Head to head ---
h2h = comparar(juan, nico, torneos)
print(f"H2H Juan vs Nico -> torneos juntos: {h2h.torneos_juntos}, kills Juan->Nico: {h2h.kills_a_sobre_b}")
assert h2h.torneos_juntos == 2  # t1 y t2 (t3 nico no jugó)
assert h2h.kills_a_sobre_b == 1

# --- Rankings ---
ranking = generar_ranking([juan, nico, fede], torneos, CriterioRanking.ESTRELLAS)
print("Ranking por estrellas:", [(str(r.jugador_id)[:8], r.valor) for r in ranking])
assert ranking[0].jugador_id == juan

# --- Logros ---
logros_juan = evaluar_logros(juan, torneos)
print("Logros de Juan:", [l.codigo for l in logros_juan])
assert "primer_torneo" in [l.codigo for l in logros_juan]
assert "primera_kill" in [l.codigo for l in logros_juan]

print("\nTodos los smoke tests pasaron correctamente.")
