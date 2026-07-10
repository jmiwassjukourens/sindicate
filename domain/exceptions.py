"""
Excepciones de negocio.

Estas excepciones representan violaciones a reglas del dominio, NO
errores técnicos. La capa de API (FastAPI) las debe capturar y
traducir a códigos HTTP apropiados (típicamente 400/409/422), pero
el dominio no sabe nada de HTTP.
"""


class DomainError(Exception):
    """Excepción base para todas las reglas de negocio del dominio."""


class JugadorYaParticipaError(DomainError):
    """Un jugador intenta participar dos veces en el mismo torneo."""


class TorneoYaFinalizadoError(DomainError):
    """Se intenta modificar resultados de un torneo ya finalizado sin pasar por corrección explícita."""


class TorneoNoFinalizadoError(DomainError):
    """Se intenta calcular estrella/premios sobre un torneo que no finalizó."""


class FinalizacionInvalidaError(DomainError):
    """
    Se intenta finalizar un torneo con datos inconsistentes, por ejemplo:
    - GANADOR_UNICO sin indicar quién es el ganador.
    - Más de un jugador marcado en posición 1 cuando el tipo es GANADOR_UNICO.
    """


class KillInvalidaError(DomainError):
    """Un kill es inválido: killer y víctima son el mismo jugador, o alguno no participó del torneo."""


class ParticipanteNoEncontradoError(DomainError):
    """Se referencia un jugador que no tiene participación en el torneo dado."""
