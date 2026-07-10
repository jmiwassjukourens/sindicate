"""
Entidades del feed social. Separadas de entities.py porque pertenecen
a un sub-dominio distinto (comunidad/interacción) aunque referencian
al torneo por id.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from .enums import TipoObjetoReaccion, TipoReaccion


@dataclass
class Comentario:
    id: UUID
    publicacion_id: UUID
    autor_id: UUID
    contenido: str
    creado_en: datetime
    comentario_padre_id: UUID | None = None  # None = comentario de primer nivel


@dataclass
class Reaccion:
    id: UUID
    autor_id: UUID
    tipo: TipoReaccion
    objeto_tipo: TipoObjetoReaccion
    objeto_id: UUID  # id de publicacion o comentario, según objeto_tipo


@dataclass
class Publicacion:
    """
    Página oficial de un torneo dentro del feed. Se genera
    automáticamente al crear el torneo (ver TorneoService), no la
    crea el usuario a mano.
    """

    id: UUID
    torneo_id: UUID
    creado_en: datetime
    comentarios: list[Comentario] = field(default_factory=list)
    reacciones: list[Reaccion] = field(default_factory=list)

    def agregar_comentario(self, comentario: Comentario) -> None:
        self.comentarios.append(comentario)
