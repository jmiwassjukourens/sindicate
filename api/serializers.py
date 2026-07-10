from domain.entities import Participacion, Torneo
from domain.social import Comentario, Publicacion, Reaccion
from domain.services.estadisticas import EstadisticasJugador
from domain.services.head_to_head import HeadToHead
from domain.services.logros import Logro
from domain.services.rankings import PosicionRanking
from api.schemas import (
    ComentarioResponse,
    EstadisticasResponse,
    HeadToHeadResponse,
    KillResponse,
    LogroResponse,
    ParticipacionResponse,
    PosicionRankingResponse,
    PublicacionDetalleResponse,
    PublicacionResponse,
    ReaccionResponse,
    TorneoResponse,
    UsuarioResponse,
)


def usuario_to_response(usuario) -> UsuarioResponse:
    return UsuarioResponse(
        id=usuario.id,
        nombre=usuario.nombre,
        apellido=usuario.apellido,
        nickname=usuario.nickname,
        email=usuario.email,
        fecha_ingreso=usuario.fecha_ingreso,
        avatar_url=usuario.avatar_url,
        biografia=usuario.biografia,
        es_admin=usuario.es_admin,
        nombre_completo=usuario.nombre_completo,
    )


def participacion_to_response(p: Participacion) -> ParticipacionResponse:
    return ParticipacionResponse(
        id=p.id,
        jugador_id=p.jugador_id,
        buy_in_pagado=p.buy_in_pagado,
        cantidad_rebuys=p.cantidad_rebuys,
        addon=p.addon,
        posicion_final=p.posicion_final,
        premio_obtenido=p.premio_obtenido,
        total_invertido=p.total_invertido,
        resultado_neto=p.resultado_neto,
        cobro=p.cobro,
    )


def torneo_to_response(torneo: Torneo) -> TorneoResponse:
    return TorneoResponse(
        id=torneo.id,
        fecha=torneo.fecha,
        lugar=torneo.lugar,
        buy_in=torneo.buy_in,
        estado=torneo.estado,
        tipo_finalizacion=torneo.tipo_finalizacion,
        observaciones=torneo.observaciones,
        cantidad_jugadores=torneo.cantidad_jugadores,
        participaciones=[participacion_to_response(p) for p in torneo.participaciones.values()],
        kills=[
            KillResponse(
                id=k.id,
                killer_id=k.killer_id,
                victima_id=k.victima_id,
                momento=k.momento,
                comentario=k.comentario,
            )
            for k in torneo.kills
        ],
    )


def publicacion_to_response(publicacion: Publicacion) -> PublicacionResponse:
    return PublicacionResponse(
        id=publicacion.id,
        torneo_id=publicacion.torneo_id,
        creado_en=publicacion.creado_en,
    )


def publicacion_detalle_to_response(publicacion: Publicacion) -> PublicacionDetalleResponse:
    return PublicacionDetalleResponse(
        id=publicacion.id,
        torneo_id=publicacion.torneo_id,
        creado_en=publicacion.creado_en,
        comentarios=[
            ComentarioResponse(
                id=c.id,
                publicacion_id=c.publicacion_id,
                autor_id=c.autor_id,
                contenido=c.contenido,
                creado_en=c.creado_en,
                comentario_padre_id=c.comentario_padre_id,
            )
            for c in publicacion.comentarios
        ],
        reacciones=[
            ReaccionResponse(
                id=r.id,
                autor_id=r.autor_id,
                tipo=r.tipo,
                objeto_tipo=r.objeto_tipo,
                objeto_id=r.objeto_id,
            )
            for r in publicacion.reacciones
        ],
    )


def estadisticas_to_response(stats: EstadisticasJugador) -> EstadisticasResponse:
    return EstadisticasResponse(**stats.__dict__)


def ranking_to_response(posiciones: list[PosicionRanking]) -> list[PosicionRankingResponse]:
    return [
        PosicionRankingResponse(jugador_id=p.jugador_id, valor=p.valor, posicion=p.posicion)
        for p in posiciones
    ]


def head_to_head_to_response(h2h: HeadToHead) -> HeadToHeadResponse:
    return HeadToHeadResponse(**h2h.__dict__)


def logros_to_response(logros: list[Logro]) -> list[LogroResponse]:
    return [
        LogroResponse(codigo=l.codigo, nombre=l.nombre, descripcion=l.descripcion) for l in logros
    ]
