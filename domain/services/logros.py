"""
Motor de logros.

Diseño: un Logro es una definición declarativa (código, nombre,
descripción + una función `cumple(jugador_id, torneos) -> bool`).
`evaluar_logros` corre todas las definiciones contra el historial y
devuelve los códigos que el jugador tiene desbloqueados.

Esto es intencionalmente stateless: no guarda "el jugador desbloqueó
el logro en tal fecha" (eso sí es un dato de infraestructura, porque
la fecha de desbloqueo depende de CUÁNDO se corrió el cálculo por
última vez, no se puede derivar retroactivamente de forma perfecta
salvo que se recorra el historial ordenado). Lo que el dominio
garantiza es: "dado este historial completo, ¿el jugador cumple hoy
el criterio del logro?".
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Callable
from uuid import UUID

from ..entities import Torneo
from ..enums import EstadoTorneo
from .estadisticas import calcular_estadisticas


@dataclass(frozen=True)
class Logro:
    codigo: str
    nombre: str
    descripcion: str
    cumple: Callable[[UUID, list[Torneo]], bool]


def _kills_del_jugador(jugador_id: UUID, torneos: list[Torneo]) -> list[int]:
    """Cantidad de kills por torneo (solo torneos donde participó y hubo al menos 1)."""
    resultado = []
    for t in torneos:
        if t.estado != EstadoTorneo.FINALIZADO or jugador_id not in t.participaciones:
            continue
        cantidad = sum(1 for k in t.kills if k.killer_id == jugador_id)
        if cantidad:
            resultado.append(cantidad)
    return resultado


def _max_eliminaciones_a_un_mismo_rival(jugador_id: UUID, torneos: list[Torneo]) -> int:
    contador: Counter[UUID] = Counter()
    for t in torneos:
        for k in t.kills:
            if k.killer_id == jugador_id:
                contador[k.victima_id] += 1
    return contador.most_common(1)[0][1] if contador else 0


def _mejor_racha_ganando(jugador_id: UUID, torneos: list[Torneo]) -> int:
    return calcular_estadisticas(jugador_id, torneos).mejor_racha


LOGROS: list[Logro] = [
    Logro(
        codigo="primer_torneo",
        nombre="Primer Torneo",
        descripcion="Jugaste tu primer torneo del Sindicato.",
        cumple=lambda j, t: calcular_estadisticas(j, t).torneos_jugados >= 1,
    ),
    Logro(
        codigo="primera_estrella",
        nombre="Primera Estrella",
        descripcion="Ganaste tu primer torneo con ganador único.",
        cumple=lambda j, t: calcular_estadisticas(j, t).estrellas >= 1,
    ),
    Logro(
        codigo="cinco_estrellas",
        nombre="Cinco Estrellas",
        descripcion="Acumulaste 5 estrellas.",
        cumple=lambda j, t: calcular_estadisticas(j, t).estrellas >= 5,
    ),
    Logro(
        codigo="diez_estrellas",
        nombre="Diez Estrellas",
        descripcion="Acumulaste 10 estrellas.",
        cumple=lambda j, t: calcular_estadisticas(j, t).estrellas >= 10,
    ),
    Logro(
        codigo="primera_kill",
        nombre="Primera Kill",
        descripcion="Eliminaste a un rival por primera vez.",
        cumple=lambda j, t: calcular_estadisticas(j, t).kills_totales >= 1,
    ),
    Logro(
        codigo="cien_kills",
        nombre="Cien Kills",
        descripcion="Acumulaste 100 eliminaciones históricas.",
        cumple=lambda j, t: calcular_estadisticas(j, t).kills_totales >= 100,
    ),
    Logro(
        codigo="rival_favorito_x10",
        nombre="Rival Favorito",
        descripcion="Eliminaste al mismo rival 10 veces.",
        cumple=lambda j, t: _max_eliminaciones_a_un_mismo_rival(j, t) >= 10,
    ),
    Logro(
        codigo="cinco_seguidas",
        nombre="Racha Sindical",
        descripcion="Ganaste 5 torneos consecutivos.",
        cumple=lambda j, t: _mejor_racha_ganando(j, t) >= 5,
    ),
    Logro(
        codigo="masacre",
        nombre="Masacre",
        descripcion="Conseguiste 5 o más kills en un mismo torneo.",
        cumple=lambda j, t: bool(_kills_del_jugador(j, t)) and max(_kills_del_jugador(j, t)) >= 5,
    ),
]


def evaluar_logros(jugador_id: UUID, torneos: list[Torneo]) -> list[Logro]:
    """Devuelve los logros que el jugador tiene desbloqueados HOY dado el historial completo."""
    return [logro for logro in LOGROS if logro.cumple(jugador_id, torneos)]
