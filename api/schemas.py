from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from domain.enums import EstadoTorneo, TipoFinalizacion, TipoObjetoReaccion, TipoReaccion
from domain.services.rankings import CriterioRanking


class UsuarioCreate(BaseModel):
    nombre: str
    apellido: str
    nickname: str
    email: EmailStr
    password: str = Field(min_length=6)
    avatar_url: str | None = None
    biografia: str | None = None
    es_admin: bool = False


class UsuarioRegistro(BaseModel):
    nombre: str
    apellido: str
    nickname: str
    email: EmailStr
    password: str = Field(min_length=6)
    avatar_url: str | None = None
    biografia: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    usuario: "UsuarioResponse"


class UsuarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    nombre: str
    apellido: str
    nickname: str
    email: str
    fecha_ingreso: date
    avatar_url: str | None
    biografia: str | None
    es_admin: bool
    nombre_completo: str


class TorneoCreate(BaseModel):
    fecha: date
    lugar: str
    buy_in: float
    observaciones: str | None = None


class ParticipacionResponse(BaseModel):
    id: UUID
    jugador_id: UUID
    buy_in_pagado: float
    cantidad_rebuys: int
    addon: bool
    posicion_final: int | None
    premio_obtenido: float
    total_invertido: float
    resultado_neto: float
    cobro: bool


class KillResponse(BaseModel):
    id: UUID
    killer_id: UUID
    victima_id: UUID
    momento: datetime
    comentario: str | None


class TorneoResponse(BaseModel):
    id: UUID
    fecha: date
    lugar: str
    buy_in: float
    estado: EstadoTorneo
    tipo_finalizacion: TipoFinalizacion | None
    observaciones: str | None
    cantidad_jugadores: int
    participaciones: list[ParticipacionResponse]
    kills: list[KillResponse]


class ParticipanteCreate(BaseModel):
    jugador_id: UUID
    buy_in_pagado: float | None = None
    cantidad_rebuys: int = 0
    addon: bool = False


class KillCreate(BaseModel):
    killer_id: UUID
    victima_id: UUID
    momento: datetime | None = None
    comentario: str | None = None


class ResultadoParticipacion(BaseModel):
    jugador_id: UUID
    posicion_final: int
    premio_obtenido: float = 0.0


class FinalizarTorneoRequest(BaseModel):
    tipo: TipoFinalizacion
    ganador_id: UUID | None = None
    resultados: list[ResultadoParticipacion] | None = None


class CorregirTorneoRequest(BaseModel):
    tipo: TipoFinalizacion
    ganador_id: UUID | None = None
    resultados: list[ResultadoParticipacion] | None = None


class ActualizarResultadosRequest(BaseModel):
    resultados: list[ResultadoParticipacion]


class PublicacionResponse(BaseModel):
    id: UUID
    torneo_id: UUID
    creado_en: datetime


class ComentarioCreate(BaseModel):
    contenido: str
    comentario_padre_id: UUID | None = None


class ComentarioResponse(BaseModel):
    id: UUID
    publicacion_id: UUID
    autor_id: UUID
    contenido: str
    creado_en: datetime
    comentario_padre_id: UUID | None


class ReaccionCreate(BaseModel):
    tipo: TipoReaccion
    objeto_tipo: TipoObjetoReaccion
    objeto_id: UUID


class ReaccionResponse(BaseModel):
    id: UUID
    autor_id: UUID
    tipo: TipoReaccion
    objeto_tipo: TipoObjetoReaccion
    objeto_id: UUID


class PublicacionDetalleResponse(PublicacionResponse):
    comentarios: list[ComentarioResponse]
    reacciones: list[ReaccionResponse]


class EstadisticasResponse(BaseModel):
    jugador_id: UUID
    torneos_jugados: int
    estrellas: int
    earnings: float
    total_buyins_pagados: float
    roi: float | None
    primeros_puestos: int
    segundos_puestos: int
    porcentaje_cobros: float
    promedio_posicion: float | None
    mayor_premio: float
    racha_actual: int
    mejor_racha: int
    kills_totales: int
    promedio_kills: float
    rival_mas_eliminado: tuple[UUID, int] | None
    nemesis: tuple[UUID, int] | None


class PosicionRankingResponse(BaseModel):
    jugador_id: UUID
    valor: float
    posicion: int


class HeadToHeadResponse(BaseModel):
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


class LogroResponse(BaseModel):
    codigo: str
    nombre: str
    descripcion: str


class TorneoConPublicacionResponse(BaseModel):
    torneo: TorneoResponse
    publicacion: PublicacionResponse
