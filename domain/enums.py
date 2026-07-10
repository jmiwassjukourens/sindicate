"""
Enums del dominio de Sindicato del All In.

Se mantienen deliberadamente simples (str, Enum) para que sean
serializables directamente en respuestas de FastAPI/Pydantic sin
conversión adicional.
"""

from enum import Enum


class EstadoTorneo(str, Enum):
    PROGRAMADO = "programado"
    EN_CURSO = "en_curso"
    FINALIZADO = "finalizado"
    CANCELADO = "cancelado"


class TipoFinalizacion(str, Enum):
    """
    Cómo terminó un torneo finalizado.

    GANADOR_UNICO -> se juega hasta que queda un solo jugador con fichas.
                      Ese jugador recibe la estrella.
    DEAL          -> los jugadores restantes acuerdan repartir premios
                      (chop). Puede haber premios económicos, pero
                      NUNCA se entrega estrella en este caso.
    """

    GANADOR_UNICO = "ganador_unico"
    DEAL = "deal"


class TipoReaccion(str, Enum):
    """Set cerrado de reacciones permitidas (evita spam de emojis libres)."""

    FUEGO = "🔥"
    RISA = "😂"
    LLANTO = "😭"
    APLAUSO = "👏"
    CALAVERA = "💀"
    PULGAR_ARRIBA = "👍"


class TipoObjetoReaccion(str, Enum):
    PUBLICACION = "publicacion"
    COMENTARIO = "comentario"
