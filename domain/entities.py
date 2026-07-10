"""
Entidades centrales del dominio.

Decisión de diseño clave: Torneo actúa como AGGREGATE ROOT sobre sus
Participaciones y Kills. Esto es intencional: la regla más importante
del sistema ("una estrella solo existe si hubo ganador único, nunca
en un deal") es una invariante que involucra al torneo COMPLETO, no a
una participación aislada. Si esa regla viviera en Participacion,
sería posible construir un estado inconsistente (ej. dos ganadores
únicos, o una estrella en un deal) sin que nadie lo impida.

Nada de esto persiste en la base de datos tal cual: son objetos de
dominio puros (sin ORM). La capa de infraestructura se encarga de
mapearlos a modelos de SQLAlchemy.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from uuid import UUID

from .enums import EstadoTorneo, TipoFinalizacion
from .exceptions import (
    FinalizacionInvalidaError,
    JugadorYaParticipaError,
    KillInvalidaError,
    ParticipanteNoEncontradoError,
    TorneoNoFinalizadoError,
    TorneoYaFinalizadoError,
)


@dataclass
class Usuario:
    id: UUID
    nombre: str
    apellido: str
    nickname: str
    email: str
    password_hash: str
    fecha_ingreso: date
    avatar_url: str | None = None
    biografia: str | None = None
    es_admin: bool = False

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombre} {self.apellido}"


@dataclass
class Participacion:
    """
    Desempeño de UN jugador en UN torneo. Es la fuente de verdad
    atómica desde la que se derivan todas las estadísticas.

    No almacena "obtuvo_estrella": eso se deriva en tiempo de consulta
    a partir de Torneo.tipo_finalizacion y posicion_final, para que
    sea imposible que quede desincronizado de la regla de negocio.
    """

    id: UUID
    jugador_id: UUID
    torneo_id: UUID
    buy_in_pagado: float
    cantidad_rebuys: int = 0
    addon: bool = False
    posicion_final: int | None = None  # None hasta que el torneo finalice
    premio_obtenido: float = 0.0
    observaciones: str | None = None

    @property
    def total_invertido(self) -> float:
        """buy-in + rebuys, asumiendo mismo costo por rebuy que el buy-in inicial."""
        return self.buy_in_pagado * (1 + self.cantidad_rebuys)

    @property
    def resultado_neto(self) -> float:
        return self.premio_obtenido - self.total_invertido

    @property
    def cobro(self) -> bool:
        return self.premio_obtenido > 0


@dataclass
class Kill:
    id: UUID
    torneo_id: UUID
    killer_id: UUID
    victima_id: UUID
    momento: datetime
    comentario: str | None = None


@dataclass
class Torneo:
    id: UUID
    fecha: date
    lugar: str
    buy_in: float
    estado: EstadoTorneo = EstadoTorneo.PROGRAMADO
    tipo_finalizacion: TipoFinalizacion | None = None
    observaciones: str | None = None

    participaciones: dict[UUID, Participacion] = field(default_factory=dict)
    kills: list[Kill] = field(default_factory=list)

    # ---------- Participantes ----------

    def agregar_participante(self, participacion: Participacion) -> None:
        if participacion.jugador_id in self.participaciones:
            raise JugadorYaParticipaError(
                f"El jugador {participacion.jugador_id} ya participa en este torneo."
            )
        self.participaciones[participacion.jugador_id] = participacion

    @property
    def cantidad_jugadores(self) -> int:
        return len(self.participaciones)

    def _participacion_de(self, jugador_id: UUID) -> Participacion:
        try:
            return self.participaciones[jugador_id]
        except KeyError as exc:
            raise ParticipanteNoEncontradoError(
                f"El jugador {jugador_id} no participa en este torneo."
            ) from exc

    # ---------- Kills ----------

    def registrar_kill(
        self, killer_id: UUID, victima_id: UUID, momento: datetime, comentario: str | None = None
    ) -> Kill:
        if killer_id == victima_id:
            raise KillInvalidaError("Un jugador no puede eliminarse a sí mismo.")
        # valida que ambos hayan participado del torneo
        self._participacion_de(killer_id)
        self._participacion_de(victima_id)

        from uuid import uuid4  # import local para no ensuciar el encabezado

        kill = Kill(
            id=uuid4(),
            torneo_id=self.id,
            killer_id=killer_id,
            victima_id=victima_id,
            momento=momento,
            comentario=comentario,
        )
        self.kills.append(kill)
        return kill

    # ---------- Finalización (la regla de negocio más importante) ----------

    def iniciar(self) -> None:
        if self.estado != EstadoTorneo.PROGRAMADO:
            raise FinalizacionInvalidaError(
                "Solo se puede iniciar un torneo en estado programado."
            )
        self.estado = EstadoTorneo.EN_CURSO

    def cancelar(self) -> None:
        if self.estado == EstadoTorneo.FINALIZADO:
            raise TorneoYaFinalizadoError(
                "No se puede cancelar un torneo ya finalizado."
            )
        self.estado = EstadoTorneo.CANCELADO

    def actualizar_resultados_participacion(
        self,
        jugador_id: UUID,
        posicion_final: int | None = None,
        premio_obtenido: float | None = None,
        cantidad_rebuys: int | None = None,
        addon: bool | None = None,
    ) -> Participacion:
        if self.estado == EstadoTorneo.FINALIZADO:
            raise TorneoYaFinalizadoError(
                "El torneo ya está finalizado. Usá el flujo de corrección de resultados."
            )
        participacion = self._participacion_de(jugador_id)
        if posicion_final is not None:
            participacion.posicion_final = posicion_final
        if premio_obtenido is not None:
            participacion.premio_obtenido = premio_obtenido
        if cantidad_rebuys is not None:
            participacion.cantidad_rebuys = cantidad_rebuys
        if addon is not None:
            participacion.addon = addon
        return participacion

    def finalizar(
        self,
        tipo: TipoFinalizacion,
        ganador_id: UUID | None = None,
    ) -> None:
        """
        Finaliza el torneo. Esta es la ÚNICA vía por la que un torneo
        puede pasar a estado FINALIZADO, y es donde se hace cumplir
        la regla de la estrella:

        - GANADOR_UNICO exige un ganador_id válido, y a ESE jugador
          (y solo a ese) se le podrá reconocer la estrella.
        - DEAL no admite ganador_id: por definición, en un reparto de
          premios nadie recibe estrella, aunque haya premios en juego.
        """
        if self.estado == EstadoTorneo.FINALIZADO:
            raise TorneoYaFinalizadoError(
                "El torneo ya está finalizado. Usá el flujo de corrección de resultados."
            )

        if tipo == TipoFinalizacion.GANADOR_UNICO:
            if ganador_id is None:
                raise FinalizacionInvalidaError(
                    "Un torneo con ganador único requiere indicar el ganador."
                )
            ganador = self._participacion_de(ganador_id)
            if ganador.posicion_final != 1:
                raise FinalizacionInvalidaError(
                    "El ganador declarado no tiene posición final 1."
                )
        elif tipo == TipoFinalizacion.DEAL and ganador_id is not None:
            raise FinalizacionInvalidaError(
                "Un torneo finalizado por deal/chop no debe tener un ganador único asociado."
            )

        self.tipo_finalizacion = tipo
        self.estado = EstadoTorneo.FINALIZADO

    def obtuvo_estrella(self, jugador_id: UUID) -> bool:
        """
        Única fuente de verdad sobre si un jugador ganó estrella en
        este torneo. Se deriva, nunca se almacena.
        """
        if self.estado != EstadoTorneo.FINALIZADO:
            raise TorneoNoFinalizadoError("El torneo todavía no finalizó.")

        if self.tipo_finalizacion != TipoFinalizacion.GANADOR_UNICO:
            return False

        participacion = self.participaciones.get(jugador_id)
        return participacion is not None and participacion.posicion_final == 1

    def corregir_finalizacion(
        self,
        tipo: TipoFinalizacion,
        ganador_id: UUID | None = None,
    ) -> None:
        """Flujo explícito de corrección para torneos ya finalizados."""
        if self.estado != EstadoTorneo.FINALIZADO:
            raise TorneoNoFinalizadoError(
                "Solo se pueden corregir resultados de torneos finalizados."
            )

        if tipo == TipoFinalizacion.GANADOR_UNICO:
            if ganador_id is None:
                raise FinalizacionInvalidaError(
                    "Un torneo con ganador único requiere indicar el ganador."
                )
            ganador = self._participacion_de(ganador_id)
            if ganador.posicion_final != 1:
                raise FinalizacionInvalidaError(
                    "El ganador declarado no tiene posición final 1."
                )
        elif tipo == TipoFinalizacion.DEAL and ganador_id is not None:
            raise FinalizacionInvalidaError(
                "Un torneo finalizado por deal/chop no debe tener un ganador único asociado."
            )

        self.tipo_finalizacion = tipo

    def corregir_resultados_participacion(
        self,
        jugador_id: UUID,
        posicion_final: int | None = None,
        premio_obtenido: float | None = None,
        cantidad_rebuys: int | None = None,
        addon: bool | None = None,
    ) -> Participacion:
        if self.estado != EstadoTorneo.FINALIZADO:
            raise TorneoNoFinalizadoError(
                "Solo se pueden corregir resultados de torneos finalizados."
            )
        participacion = self._participacion_de(jugador_id)
        if posicion_final is not None:
            participacion.posicion_final = posicion_final
        if premio_obtenido is not None:
            participacion.premio_obtenido = premio_obtenido
        if cantidad_rebuys is not None:
            participacion.cantidad_rebuys = cantidad_rebuys
        if addon is not None:
            participacion.addon = addon
        return participacion
