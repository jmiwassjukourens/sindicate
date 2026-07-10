"""
Servicio de dominio para calcular estadísticas de un jugador.

Principio clave del spec: "no se desea almacenar estadísticas
calculadas como datos permanentes siempre que puedan derivarse de
las participaciones". Por eso esto es una función pura: recibe el
historial (torneos con sus participaciones y kills) y devuelve un
objeto de estadísticas en memoria. No hay estado ni cache acá; si se
necesita performance, la cache se resuelve en infraestructura
(ej. tabla materializada o Redis), nunca en el dominio.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from uuid import UUID

from ..entities import Torneo
from ..enums import EstadoTorneo


@dataclass(frozen=True)
class EstadisticasJugador:
    jugador_id: UUID
    torneos_jugados: int
    estrellas: int
    earnings: float
    total_buyins_pagados: float
    roi: float | None  # None si nunca pagó buy-in (evita división por cero)
    primeros_puestos: int
    segundos_puestos: int
    porcentaje_cobros: float
    promedio_posicion: float | None
    mayor_premio: float
    racha_actual: int
    mejor_racha: int
    kills_totales: int
    promedio_kills: float
    rival_mas_eliminado: tuple[UUID, int] | None  # (jugador_id, veces)
    nemesis: tuple[UUID, int] | None  # quién más lo eliminó a él


def _torneos_finalizados_del_jugador(
    jugador_id: UUID, torneos: list[Torneo]
) -> list[Torneo]:
    return [
        t
        for t in torneos
        if t.estado == EstadoTorneo.FINALIZADO and jugador_id in t.participaciones
    ]


def calcular_estadisticas(jugador_id: UUID, torneos: list[Torneo]) -> EstadisticasJugador:
    jugados = _torneos_finalizados_del_jugador(jugador_id, torneos)
    # orden cronológico: necesario para calcular rachas correctamente
    jugados.sort(key=lambda t: t.fecha)

    if not jugados:
        return EstadisticasJugador(
            jugador_id=jugador_id,
            torneos_jugados=0,
            estrellas=0,
            earnings=0.0,
            total_buyins_pagados=0.0,
            roi=None,
            primeros_puestos=0,
            segundos_puestos=0,
            porcentaje_cobros=0.0,
            promedio_posicion=None,
            mayor_premio=0.0,
            racha_actual=0,
            mejor_racha=0,
            kills_totales=0,
            promedio_kills=0.0,
            rival_mas_eliminado=None,
            nemesis=None,
        )

    estrellas = 0
    earnings = 0.0
    total_buyins = 0.0
    primeros = 0
    segundos = 0
    cobros = 0
    posiciones: list[int] = []
    mayor_premio = 0.0

    racha_actual = 0
    mejor_racha = 0

    victimas: Counter[UUID] = Counter()
    verdugos: Counter[UUID] = Counter()
    kills_totales = 0

    for torneo in jugados:
        participacion = torneo.participaciones[jugador_id]

        total_buyins += participacion.total_invertido
        earnings += participacion.premio_obtenido
        mayor_premio = max(mayor_premio, participacion.premio_obtenido)

        if participacion.posicion_final is not None:
            posiciones.append(participacion.posicion_final)
            if participacion.posicion_final == 1:
                primeros += 1
            elif participacion.posicion_final == 2:
                segundos += 1

        if participacion.cobro:
            cobros += 1

        gano_estrella = torneo.obtuvo_estrella(jugador_id)
        if gano_estrella:
            estrellas += 1
            racha_actual += 1
            mejor_racha = max(mejor_racha, racha_actual)
        else:
            racha_actual = 0

        for kill in torneo.kills:
            if kill.killer_id == jugador_id:
                victimas[kill.victima_id] += 1
                kills_totales += 1
            if kill.victima_id == jugador_id:
                verdugos[kill.killer_id] += 1

    torneos_jugados = len(jugados)
    roi = (earnings - total_buyins) / total_buyins if total_buyins > 0 else None
    promedio_posicion = sum(posiciones) / len(posiciones) if posiciones else None
    porcentaje_cobros = (cobros / torneos_jugados) * 100
    promedio_kills = kills_totales / torneos_jugados

    rival_mas_eliminado = victimas.most_common(1)[0] if victimas else None
    nemesis = verdugos.most_common(1)[0] if verdugos else None

    return EstadisticasJugador(
        jugador_id=jugador_id,
        torneos_jugados=torneos_jugados,
        estrellas=estrellas,
        earnings=earnings,
        total_buyins_pagados=total_buyins,
        roi=roi,
        primeros_puestos=primeros,
        segundos_puestos=segundos,
        porcentaje_cobros=porcentaje_cobros,
        promedio_posicion=promedio_posicion,
        mayor_premio=mayor_premio,
        racha_actual=racha_actual,
        mejor_racha=mejor_racha,
        kills_totales=kills_totales,
        promedio_kills=promedio_kills,
        rival_mas_eliminado=rival_mas_eliminado,
        nemesis=nemesis,
    )
