from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from domain.enums import EstadoTorneo, TipoFinalizacion, TipoObjetoReaccion, TipoReaccion
from infrastructure.database import Base


class UsuarioModel(Base):
    __tablename__ = "usuarios"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    apellido: Mapped[str] = mapped_column(String(100), nullable=False)
    nickname: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    fecha_ingreso: Mapped[date] = mapped_column(Date, nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(String(500))
    biografia: Mapped[str | None] = mapped_column(Text)
    es_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class TorneoModel(Base):
    __tablename__ = "torneos"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    lugar: Mapped[str] = mapped_column(String(200), nullable=False)
    buy_in: Mapped[float] = mapped_column(Float, nullable=False)
    estado: Mapped[EstadoTorneo] = mapped_column(
        Enum(EstadoTorneo, values_callable=lambda e: [x.value for x in e]),
        default=EstadoTorneo.PROGRAMADO,
        nullable=False,
    )
    tipo_finalizacion: Mapped[TipoFinalizacion | None] = mapped_column(
        Enum(TipoFinalizacion, values_callable=lambda e: [x.value for x in e]),
        nullable=True,
    )
    observaciones: Mapped[str | None] = mapped_column(Text)

    participaciones: Mapped[list["ParticipacionModel"]] = relationship(
        back_populates="torneo", cascade="all, delete-orphan"
    )
    kills: Mapped[list["KillModel"]] = relationship(
        back_populates="torneo", cascade="all, delete-orphan"
    )
    publicacion: Mapped["PublicacionModel | None"] = relationship(
        back_populates="torneo", uselist=False, cascade="all, delete-orphan"
    )


class ParticipacionModel(Base):
    __tablename__ = "participaciones"
    __table_args__ = (UniqueConstraint("jugador_id", "torneo_id", name="uq_participacion_jugador_torneo"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    jugador_id: Mapped[UUID] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    torneo_id: Mapped[UUID] = mapped_column(ForeignKey("torneos.id"), nullable=False)
    buy_in_pagado: Mapped[float] = mapped_column(Float, nullable=False)
    cantidad_rebuys: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    addon: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    posicion_final: Mapped[int | None] = mapped_column(Integer)
    premio_obtenido: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    observaciones: Mapped[str | None] = mapped_column(Text)

    torneo: Mapped[TorneoModel] = relationship(back_populates="participaciones")


class KillModel(Base):
    __tablename__ = "kills"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    torneo_id: Mapped[UUID] = mapped_column(ForeignKey("torneos.id"), nullable=False)
    killer_id: Mapped[UUID] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    victima_id: Mapped[UUID] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    momento: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    comentario: Mapped[str | None] = mapped_column(Text)

    torneo: Mapped[TorneoModel] = relationship(back_populates="kills")


class PublicacionModel(Base):
    __tablename__ = "publicaciones"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    torneo_id: Mapped[UUID] = mapped_column(ForeignKey("torneos.id"), unique=True, nullable=False)
    creado_en: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    torneo: Mapped[TorneoModel] = relationship(back_populates="publicacion")
    comentarios: Mapped[list["ComentarioModel"]] = relationship(
        back_populates="publicacion", cascade="all, delete-orphan"
    )
    reacciones: Mapped[list["ReaccionModel"]] = relationship(
        back_populates="publicacion",
        cascade="all, delete-orphan",
        foreign_keys="ReaccionModel.publicacion_id",
    )


class ComentarioModel(Base):
    __tablename__ = "comentarios"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    publicacion_id: Mapped[UUID] = mapped_column(ForeignKey("publicaciones.id"), nullable=False)
    autor_id: Mapped[UUID] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    contenido: Mapped[str] = mapped_column(Text, nullable=False)
    creado_en: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    comentario_padre_id: Mapped[UUID | None] = mapped_column(ForeignKey("comentarios.id"))

    publicacion: Mapped[PublicacionModel] = relationship(back_populates="comentarios")


class ReaccionModel(Base):
    __tablename__ = "reacciones"
    __table_args__ = (
        UniqueConstraint(
            "autor_id", "objeto_tipo", "objeto_id", name="uq_reaccion_autor_objeto"
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    autor_id: Mapped[UUID] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    tipo: Mapped[TipoReaccion] = mapped_column(
        Enum(TipoReaccion, values_callable=lambda e: [x.value for x in e]),
        nullable=False,
    )
    objeto_tipo: Mapped[TipoObjetoReaccion] = mapped_column(
        Enum(TipoObjetoReaccion, values_callable=lambda e: [x.value for x in e]),
        nullable=False,
    )
    objeto_id: Mapped[UUID] = mapped_column(nullable=False)
    publicacion_id: Mapped[UUID | None] = mapped_column(ForeignKey("publicaciones.id"))

    publicacion: Mapped[PublicacionModel | None] = relationship(
        back_populates="reacciones", foreign_keys=[publicacion_id]
    )
