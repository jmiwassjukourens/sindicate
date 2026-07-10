"""
Comparación directa entre dos jugadores. Reutiliza calcular_estadisticas
para no duplicar lógica de agregación, y agrega la parte específica de
"torneos jugados juntos" y kills cruzadas.
"""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from ..entities import Torneo
from ..enums import EstadoTorneo
from .estadisticas import EstadisticasJugador, calcular_estadisticas


@dataclass(frozen=True)
class HeadToHead:
    jugador_a: UUID
    jugador_b: UUID
    torneos_juntos: int
    victorias_a: int
    victorias_b: int
    estrellas_a: int
    estrellas_b: int
    earnings_a: float
    earnings_b: float
    kills_a_sobre_b: int
    kills_b_sobre_a: int
    roi_a: float | None
    roi_b: float | None
    promedio_posicion_a: float | None
    promedio_posicion_b: float | None


def comparar(
    jugador_a: UUID, jugador_b: UUID, torneos: list[Torneo]
) -> HeadToHead:
    torneos_juntos = [
        t
        for t in torneos
        if t.estado == EstadoTorneo.FINALIZADO
        and jugador_a in t.participaciones
        and jugador_b in t.participaciones
    ]

    stats_a: EstadisticasJugador = calcular_estadisticas(jugador_a, torneos_juntos)
    stats_b: EstadisticasJugador = calcular_estadisticas(jugador_b, torneos_juntos)

    kills_a_sobre_b = sum(
        1
        for t in torneos_juntos
        for k in t.kills
        if k.killer_id == jugador_a and k.victima_id == jugador_b
    )
    kills_b_sobre_a = sum(
        1
        for t in torneos_juntos
        for k in t.kills
        if k.killer_id == jugador_b and k.victima_id == jugador_a
    )

    return HeadToHead(
        jugador_a=jugador_a,
        jugador_b=jugador_b,
        torneos_juntos=len(torneos_juntos),
        victorias_a=stats_a.primeros_puestos,
        victorias_b=stats_b.primeros_puestos,
        estrellas_a=stats_a.estrellas,
        estrellas_b=stats_b.estrellas,
        earnings_a=stats_a.earnings,
        earnings_b=stats_b.earnings,
        kills_a_sobre_b=kills_a_sobre_b,
        kills_b_sobre_a=kills_b_sobre_a,
        roi_a=stats_a.roi,
        roi_b=stats_b.roi,
        promedio_posicion_a=stats_a.promedio_posicion,
        promedio_posicion_b=stats_b.promedio_posicion,
    )
