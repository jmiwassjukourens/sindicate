from datetime import date
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from domain.entities import Torneo, Usuario
from domain.social import Publicacion
from infrastructure.mappers import (
    publicacion_to_domain,
    publicacion_to_model,
    torneo_to_domain,
    torneo_to_model,
    usuario_to_domain,
    usuario_to_model,
)
from infrastructure.models import (
    ComentarioModel,
    PublicacionModel,
    ReaccionModel,
    TorneoModel,
    UsuarioModel,
)


class SQLAlchemyUsuarioRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, usuario: Usuario) -> Usuario:
        existing = self._session.get(UsuarioModel, usuario.id)
        if existing:
            existing.nombre = usuario.nombre
            existing.apellido = usuario.apellido
            existing.nickname = usuario.nickname
            existing.email = usuario.email
            existing.password_hash = usuario.password_hash
            existing.fecha_ingreso = usuario.fecha_ingreso
            existing.avatar_url = usuario.avatar_url
            existing.biografia = usuario.biografia
            existing.es_admin = usuario.es_admin
        else:
            self._session.add(usuario_to_model(usuario))
        self._session.flush()
        return usuario

    def get_by_id(self, usuario_id: UUID) -> Usuario | None:
        model = self._session.get(UsuarioModel, usuario_id)
        return usuario_to_domain(model) if model else None

    def get_by_email(self, email: str) -> Usuario | None:
        stmt = select(UsuarioModel).where(UsuarioModel.email == email)
        model = self._session.scalar(stmt)
        return usuario_to_domain(model) if model else None

    def list_all(self) -> list[Usuario]:
        models = self._session.scalars(select(UsuarioModel).order_by(UsuarioModel.nickname)).all()
        return [usuario_to_domain(m) for m in models]


class SQLAlchemyTorneoRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def _load_options(self):
        return (
            selectinload(TorneoModel.participaciones),
            selectinload(TorneoModel.kills),
        )

    def save(self, torneo: Torneo) -> Torneo:
        from infrastructure.models import KillModel, ParticipacionModel

        existing = self._session.scalar(
            select(TorneoModel)
            .where(TorneoModel.id == torneo.id)
            .options(*self._load_options())
        )
        if existing:
            existing.fecha = torneo.fecha
            existing.lugar = torneo.lugar
            existing.buy_in = torneo.buy_in
            existing.estado = torneo.estado
            existing.tipo_finalizacion = torneo.tipo_finalizacion
            existing.observaciones = torneo.observaciones

            existing.participaciones.clear()
            existing.kills.clear()
            for p in torneo.participaciones.values():
                existing.participaciones.append(
                    ParticipacionModel(
                        id=p.id,
                        jugador_id=p.jugador_id,
                        torneo_id=torneo.id,
                        buy_in_pagado=p.buy_in_pagado,
                        cantidad_rebuys=p.cantidad_rebuys,
                        addon=p.addon,
                        posicion_final=p.posicion_final,
                        premio_obtenido=p.premio_obtenido,
                        observaciones=p.observaciones,
                    )
                )
            for k in torneo.kills:
                existing.kills.append(
                    KillModel(
                        id=k.id,
                        torneo_id=torneo.id,
                        killer_id=k.killer_id,
                        victima_id=k.victima_id,
                        momento=k.momento,
                        comentario=k.comentario,
                    )
                )
        else:
            self._session.add(torneo_to_model(torneo))
        self._session.flush()
        return torneo

    def get_by_id(self, torneo_id: UUID) -> Torneo | None:
        stmt = (
            select(TorneoModel)
            .where(TorneoModel.id == torneo_id)
            .options(*self._load_options())
        )
        model = self._session.scalar(stmt)
        return torneo_to_domain(model) if model else None

    def list_all(self) -> list[Torneo]:
        stmt = select(TorneoModel).options(*self._load_options()).order_by(TorneoModel.fecha.desc())
        models = self._session.scalars(stmt).all()
        return [torneo_to_domain(m) for m in models]

    def list_by_date_range(
        self, fecha_desde: date | None = None, fecha_hasta: date | None = None
    ) -> list[Torneo]:
        stmt = select(TorneoModel).options(*self._load_options())
        if fecha_desde:
            stmt = stmt.where(TorneoModel.fecha >= fecha_desde)
        if fecha_hasta:
            stmt = stmt.where(TorneoModel.fecha <= fecha_hasta)
        stmt = stmt.order_by(TorneoModel.fecha.desc())
        models = self._session.scalars(stmt).all()
        return [torneo_to_domain(m) for m in models]


class SQLAlchemyPublicacionRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def _load_options(self):
        return (
            selectinload(PublicacionModel.comentarios),
            selectinload(PublicacionModel.reacciones),
        )

    def save(self, publicacion: Publicacion) -> Publicacion:
        existing = self._session.scalar(
            select(PublicacionModel)
            .where(PublicacionModel.id == publicacion.id)
            .options(*self._load_options())
        )
        if existing:
            existing.torneo_id = publicacion.torneo_id
            existing.creado_en = publicacion.creado_en
            existing.comentarios.clear()
            existing.reacciones.clear()
            for c in publicacion.comentarios:
                existing.comentarios.append(
                    ComentarioModel(
                        id=c.id,
                        publicacion_id=publicacion.id,
                        autor_id=c.autor_id,
                        contenido=c.contenido,
                        creado_en=c.creado_en,
                        comentario_padre_id=c.comentario_padre_id,
                    )
                )
            for r in publicacion.reacciones:
                existing.reacciones.append(
                    ReaccionModel(
                        id=r.id,
                        autor_id=r.autor_id,
                        tipo=r.tipo,
                        objeto_tipo=r.objeto_tipo,
                        objeto_id=r.objeto_id,
                        publicacion_id=publicacion.id,
                    )
                )
        else:
            self._session.add(publicacion_to_model(publicacion))
        self._session.flush()
        return publicacion

    def get_by_id(self, publicacion_id: UUID) -> Publicacion | None:
        stmt = (
            select(PublicacionModel)
            .where(PublicacionModel.id == publicacion_id)
            .options(*self._load_options())
        )
        model = self._session.scalar(stmt)
        return publicacion_to_domain(model) if model else None

    def get_by_torneo_id(self, torneo_id: UUID) -> Publicacion | None:
        stmt = (
            select(PublicacionModel)
            .where(PublicacionModel.torneo_id == torneo_id)
            .options(*self._load_options())
        )
        model = self._session.scalar(stmt)
        return publicacion_to_domain(model) if model else None

    def list_all(self) -> list[Publicacion]:
        stmt = (
            select(PublicacionModel)
            .options(*self._load_options())
            .order_by(PublicacionModel.creado_en.desc())
        )
        models = self._session.scalars(stmt).all()
        return [publicacion_to_domain(m) for m in models]
