"""
Rankings del grupo. Se calculan sobre TODOS los jugadores a partir de
sus EstadisticasJugador individuales — de nuevo, nada persistido.

El filtro por rango de fechas se resuelve ANTES de llegar acá: quien
llama a `generar_ranking` ya filtró la lista de `torneos` por fecha
(ver capa de infraestructura/repositorio). El dominio no sabe de
"hoy" ni de queries; solo ordena lo que le pasan.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from uuid import UUID

from ..entities import Torneo
from .estadisticas import calcular_estadisticas


class CriterioRanking(str, Enum):
    ESTRELLAS = "estrellas"
    EARNINGS = "earnings"
    ROI = "roi"
    VICTORIAS = "victorias"
    SEGUNDOS_PUESTOS = "segundos_puestos"
    KILLS = "kills"
    COBROS = "cobros"


@dataclass(frozen=True)
class PosicionRanking:
    jugador_id: UUID
    valor: float
    posicion: int


_EXTRACTORES = {
    CriterioRanking.ESTRELLAS: lambda s: s.estrellas,
    CriterioRanking.EARNINGS: lambda s: s.earnings,
    CriterioRanking.ROI: lambda s: s.roi if s.roi is not None else float("-inf"),
    CriterioRanking.VICTORIAS: lambda s: s.primeros_puestos,
    CriterioRanking.SEGUNDOS_PUESTOS: lambda s: s.segundos_puestos,
    CriterioRanking.KILLS: lambda s: s.kills_totales,
    CriterioRanking.COBROS: lambda s: s.porcentaje_cobros,
}


def generar_ranking(
    jugador_ids: list[UUID], torneos: list[Torneo], criterio: CriterioRanking
) -> list[PosicionRanking]:
    extractor = _EXTRACTORES[criterio]

    valores = [
        (jugador_id, extractor(calcular_estadisticas(jugador_id, torneos)))
        for jugador_id in jugador_ids
    ]
    valores.sort(key=lambda par: par[1], reverse=True)

    return [
        PosicionRanking(jugador_id=jugador_id, valor=valor, posicion=i + 1)
        for i, (jugador_id, valor) in enumerate(valores)
    ]
