from dataclasses import dataclass
from datetime import date, datetime, timezone
from uuid import UUID, uuid4

from domain.entities import Participacion, Torneo, Usuario
from domain.enums import TipoFinalizacion, TipoObjetoReaccion, TipoReaccion
from domain.social import Comentario, Publicacion, Reaccion
from application.ports import PublicacionRepository, TorneoRepository, UsuarioRepository
from infrastructure.security import create_access_token, hash_password, verify_password


class ApplicationError(Exception):
    """Error de aplicación (recurso no encontrado, etc.)."""


class NotFoundError(ApplicationError):
    pass


class ConflictError(ApplicationError):
    pass


class UnauthorizedError(ApplicationError):
    pass


class ForbiddenError(ApplicationError):
    pass


@dataclass
class ResultadoParticipacionInput:
    jugador_id: UUID
    posicion_final: int
    premio_obtenido: float = 0.0


class UsuarioService:
    def __init__(self, usuarios: UsuarioRepository) -> None:
        self._usuarios = usuarios

    def crear_usuario(
        self,
        nombre: str,
        apellido: str,
        nickname: str,
        email: str,
        password: str,
        fecha_ingreso: date | None = None,
        avatar_url: str | None = None,
        biografia: str | None = None,
        es_admin: bool = False,
    ) -> Usuario:
        if self._usuarios.get_by_email(email):
            raise ConflictError(f"Ya existe un usuario con email {email}.")

        usuario = Usuario(
            id=uuid4(),
            nombre=nombre,
            apellido=apellido,
            nickname=nickname,
            email=email,
            password_hash=hash_password(password),
            fecha_ingreso=fecha_ingreso or date.today(),
            avatar_url=avatar_url,
            biografia=biografia,
            es_admin=es_admin,
        )
        return self._usuarios.save(usuario)

    def obtener_usuario(self, usuario_id: UUID) -> Usuario:
        usuario = self._usuarios.get_by_id(usuario_id)
        if not usuario:
            raise NotFoundError(f"Usuario {usuario_id} no encontrado.")
        return usuario

    def listar_usuarios(self) -> list[Usuario]:
        return self._usuarios.list_all()


class TorneoService:
    def __init__(
        self,
        torneos: TorneoRepository,
        publicaciones: PublicacionRepository,
        usuarios: UsuarioRepository,
    ) -> None:
        self._torneos = torneos
        self._publicaciones = publicaciones
        self._usuarios = usuarios

    def crear_torneo(
        self,
        fecha: date,
        lugar: str,
        buy_in: float,
        observaciones: str | None = None,
    ) -> tuple[Torneo, Publicacion]:
        torneo = Torneo(
            id=uuid4(),
            fecha=fecha,
            lugar=lugar,
            buy_in=buy_in,
            observaciones=observaciones,
        )
        self._torneos.save(torneo)

        publicacion = Publicacion(
            id=uuid4(),
            torneo_id=torneo.id,
            creado_en=datetime.now(timezone.utc),
        )
        self._publicaciones.save(publicacion)
        return torneo, publicacion

    def obtener_torneo(self, torneo_id: UUID) -> Torneo:
        torneo = self._torneos.get_by_id(torneo_id)
        if not torneo:
            raise NotFoundError(f"Torneo {torneo_id} no encontrado.")
        return torneo

    def listar_torneos(
        self, fecha_desde: date | None = None, fecha_hasta: date | None = None
    ) -> list[Torneo]:
        return self._torneos.list_by_date_range(fecha_desde, fecha_hasta)

    def iniciar_torneo(self, torneo_id: UUID) -> Torneo:
        torneo = self.obtener_torneo(torneo_id)
        torneo.iniciar()
        return self._torneos.save(torneo)

    def cancelar_torneo(self, torneo_id: UUID) -> Torneo:
        torneo = self.obtener_torneo(torneo_id)
        torneo.cancelar()
        return self._torneos.save(torneo)

    def agregar_participante(
        self,
        torneo_id: UUID,
        jugador_id: UUID,
        buy_in_pagado: float | None = None,
        cantidad_rebuys: int = 0,
        addon: bool = False,
    ) -> Torneo:
        torneo = self.obtener_torneo(torneo_id)
        if not self._usuarios.get_by_id(jugador_id):
            raise NotFoundError(f"Jugador {jugador_id} no encontrado.")

        participacion = Participacion(
            id=uuid4(),
            jugador_id=jugador_id,
            torneo_id=torneo_id,
            buy_in_pagado=buy_in_pagado if buy_in_pagado is not None else torneo.buy_in,
            cantidad_rebuys=cantidad_rebuys,
            addon=addon,
        )
        torneo.agregar_participante(participacion)
        return self._torneos.save(torneo)

    def registrar_kill(
        self,
        torneo_id: UUID,
        killer_id: UUID,
        victima_id: UUID,
        momento: datetime | None = None,
        comentario: str | None = None,
    ) -> Torneo:
        torneo = self.obtener_torneo(torneo_id)
        torneo.registrar_kill(
            killer_id=killer_id,
            victima_id=victima_id,
            momento=momento or datetime.now(timezone.utc),
            comentario=comentario,
        )
        return self._torneos.save(torneo)

    def actualizar_resultados(
        self,
        torneo_id: UUID,
        resultados: list[ResultadoParticipacionInput],
    ) -> Torneo:
        torneo = self.obtener_torneo(torneo_id)
        for resultado in resultados:
            torneo.actualizar_resultados_participacion(
                jugador_id=resultado.jugador_id,
                posicion_final=resultado.posicion_final,
                premio_obtenido=resultado.premio_obtenido,
            )
        return self._torneos.save(torneo)

    def finalizar_torneo(
        self,
        torneo_id: UUID,
        tipo: TipoFinalizacion,
        ganador_id: UUID | None = None,
        resultados: list[ResultadoParticipacionInput] | None = None,
    ) -> Torneo:
        torneo = self.obtener_torneo(torneo_id)
        if resultados:
            for resultado in resultados:
                torneo.actualizar_resultados_participacion(
                    jugador_id=resultado.jugador_id,
                    posicion_final=resultado.posicion_final,
                    premio_obtenido=resultado.premio_obtenido,
                )
        torneo.finalizar(tipo=tipo, ganador_id=ganador_id)
        return self._torneos.save(torneo)

    def corregir_torneo(
        self,
        torneo_id: UUID,
        tipo: TipoFinalizacion,
        ganador_id: UUID | None = None,
        resultados: list[ResultadoParticipacionInput] | None = None,
    ) -> Torneo:
        torneo = self.obtener_torneo(torneo_id)
        if resultados:
            for resultado in resultados:
                torneo.corregir_resultados_participacion(
                    jugador_id=resultado.jugador_id,
                    posicion_final=resultado.posicion_final,
                    premio_obtenido=resultado.premio_obtenido,
                )
        torneo.corregir_finalizacion(tipo=tipo, ganador_id=ganador_id)
        return self._torneos.save(torneo)


class PublicacionService:
    def __init__(
        self,
        publicaciones: PublicacionRepository,
        torneos: TorneoRepository,
        usuarios: UsuarioRepository,
    ) -> None:
        self._publicaciones = publicaciones
        self._torneos = torneos
        self._usuarios = usuarios

    def obtener_publicacion(self, publicacion_id: UUID) -> Publicacion:
        publicacion = self._publicaciones.get_by_id(publicacion_id)
        if not publicacion:
            raise NotFoundError(f"Publicación {publicacion_id} no encontrada.")
        return publicacion

    def obtener_por_torneo(self, torneo_id: UUID) -> Publicacion:
        publicacion = self._publicaciones.get_by_torneo_id(torneo_id)
        if not publicacion:
            raise NotFoundError(f"No hay publicación para el torneo {torneo_id}.")
        return publicacion

    def listar_publicaciones(self) -> list[Publicacion]:
        return self._publicaciones.list_all()

    def agregar_comentario(
        self,
        publicacion_id: UUID,
        autor_id: UUID,
        contenido: str,
        comentario_padre_id: UUID | None = None,
    ) -> Publicacion:
        publicacion = self.obtener_publicacion(publicacion_id)
        if not self._usuarios.get_by_id(autor_id):
            raise NotFoundError(f"Autor {autor_id} no encontrado.")

        if comentario_padre_id is not None:
            padre_existe = any(c.id == comentario_padre_id for c in publicacion.comentarios)
            if not padre_existe:
                raise NotFoundError(f"Comentario padre {comentario_padre_id} no encontrado.")

        comentario = Comentario(
            id=uuid4(),
            publicacion_id=publicacion_id,
            autor_id=autor_id,
            contenido=contenido,
            creado_en=datetime.now(timezone.utc),
            comentario_padre_id=comentario_padre_id,
        )
        publicacion.agregar_comentario(comentario)
        return self._publicaciones.save(publicacion)

    def agregar_reaccion(
        self,
        autor_id: UUID,
        tipo: TipoReaccion,
        objeto_tipo: TipoObjetoReaccion,
        objeto_id: UUID,
    ) -> Publicacion:
        if not self._usuarios.get_by_id(autor_id):
            raise NotFoundError(f"Autor {autor_id} no encontrado.")

        publicacion = self._resolver_publicacion(objeto_tipo, objeto_id)

        if any(
            r.autor_id == autor_id and r.objeto_tipo == objeto_tipo and r.objeto_id == objeto_id
            for r in publicacion.reacciones
        ):
            raise ConflictError("El usuario ya reaccionó a este objeto.")

        reaccion = Reaccion(
            id=uuid4(),
            autor_id=autor_id,
            tipo=tipo,
            objeto_tipo=objeto_tipo,
            objeto_id=objeto_id,
        )
        publicacion.reacciones.append(reaccion)
        return self._publicaciones.save(publicacion)

    def _resolver_publicacion(
        self, objeto_tipo: TipoObjetoReaccion, objeto_id: UUID
    ) -> Publicacion:
        if objeto_tipo == TipoObjetoReaccion.PUBLICACION:
            return self.obtener_publicacion(objeto_id)

        for publicacion in self._publicaciones.list_all():
            if any(c.id == objeto_id for c in publicacion.comentarios):
                return publicacion
        raise NotFoundError(f"Objeto {objeto_id} no encontrado para reaccionar.")


class EstadisticasService:
    def __init__(self, torneos: TorneoRepository, usuarios: UsuarioRepository) -> None:
        self._torneos = torneos
        self._usuarios = usuarios

    def _validar_jugador(self, jugador_id: UUID) -> None:
        if not self._usuarios.get_by_id(jugador_id):
            raise NotFoundError(f"Jugador {jugador_id} no encontrado.")

    def obtener_estadisticas(
        self,
        jugador_id: UUID,
        fecha_desde: date | None = None,
        fecha_hasta: date | None = None,
    ):
        from domain.services.estadisticas import calcular_estadisticas

        self._validar_jugador(jugador_id)
        torneos = self._torneos.list_by_date_range(fecha_desde, fecha_hasta)
        return calcular_estadisticas(jugador_id, torneos)

    def obtener_ranking(
        self,
        criterio,
        fecha_desde: date | None = None,
        fecha_hasta: date | None = None,
    ):
        from domain.services.rankings import generar_ranking

        jugadores = self._usuarios.list_all()
        torneos = self._torneos.list_by_date_range(fecha_desde, fecha_hasta)
        return generar_ranking([j.id for j in jugadores], torneos, criterio)

    def obtener_head_to_head(
        self,
        jugador_a: UUID,
        jugador_b: UUID,
        fecha_desde: date | None = None,
        fecha_hasta: date | None = None,
    ):
        from domain.services.head_to_head import comparar

        self._validar_jugador(jugador_a)
        self._validar_jugador(jugador_b)
        torneos = self._torneos.list_by_date_range(fecha_desde, fecha_hasta)
        return comparar(jugador_a, jugador_b, torneos)

    def obtener_logros(
        self,
        jugador_id: UUID,
        fecha_desde: date | None = None,
        fecha_hasta: date | None = None,
    ):
        from domain.services.logros import evaluar_logros

        self._validar_jugador(jugador_id)
        torneos = self._torneos.list_by_date_range(fecha_desde, fecha_hasta)
        return evaluar_logros(jugador_id, torneos)


@dataclass
class AuthToken:
    access_token: str
    token_type: str
    usuario: Usuario


class AuthService:
    def __init__(self, usuarios: UsuarioRepository) -> None:
        self._usuarios = usuarios

    def registrar(
        self,
        nombre: str,
        apellido: str,
        nickname: str,
        email: str,
        password: str,
        avatar_url: str | None = None,
        biografia: str | None = None,
    ) -> AuthToken:
        if self._usuarios.get_by_email(email):
            raise ConflictError(f"Ya existe un usuario con email {email}.")

        usuario = Usuario(
            id=uuid4(),
            nombre=nombre,
            apellido=apellido,
            nickname=nickname,
            email=email,
            password_hash=hash_password(password),
            fecha_ingreso=date.today(),
            avatar_url=avatar_url,
            biografia=biografia,
            es_admin=False,
        )
        usuario = self._usuarios.save(usuario)
        return self._emitir_token(usuario)

    def iniciar_sesion(self, email: str, password: str) -> AuthToken:
        usuario = self._usuarios.get_by_email(email)
        if not usuario or not verify_password(password, usuario.password_hash):
            raise UnauthorizedError("Email o contraseña incorrectos.")
        return self._emitir_token(usuario)

    def obtener_usuario_desde_token(self, user_id: UUID) -> Usuario:
        usuario = self._usuarios.get_by_id(user_id)
        if not usuario:
            raise UnauthorizedError("Usuario no encontrado o token inválido.")
        return usuario

    def _emitir_token(self, usuario: Usuario) -> AuthToken:
        return AuthToken(
            access_token=create_access_token(usuario.id, es_admin=usuario.es_admin),
            token_type="bearer",
            usuario=usuario,
        )
