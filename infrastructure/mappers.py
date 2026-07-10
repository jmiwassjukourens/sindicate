from domain.entities import Kill, Participacion, Torneo, Usuario
from domain.social import Comentario, Publicacion, Reaccion
from infrastructure.models import (
    ComentarioModel,
    KillModel,
    ParticipacionModel,
    PublicacionModel,
    ReaccionModel,
    TorneoModel,
    UsuarioModel,
)


def usuario_to_domain(model: UsuarioModel) -> Usuario:
    return Usuario(
        id=model.id,
        nombre=model.nombre,
        apellido=model.apellido,
        nickname=model.nickname,
        email=model.email,
        password_hash=model.password_hash,
        fecha_ingreso=model.fecha_ingreso,
        avatar_url=model.avatar_url,
        biografia=model.biografia,
        es_admin=model.es_admin,
    )


def usuario_to_model(entity: Usuario) -> UsuarioModel:
    return UsuarioModel(
        id=entity.id,
        nombre=entity.nombre,
        apellido=entity.apellido,
        nickname=entity.nickname,
        email=entity.email,
        password_hash=entity.password_hash,
        fecha_ingreso=entity.fecha_ingreso,
        avatar_url=entity.avatar_url,
        biografia=entity.biografia,
        es_admin=entity.es_admin,
    )


def participacion_to_domain(model: ParticipacionModel) -> Participacion:
    return Participacion(
        id=model.id,
        jugador_id=model.jugador_id,
        torneo_id=model.torneo_id,
        buy_in_pagado=model.buy_in_pagado,
        cantidad_rebuys=model.cantidad_rebuys,
        addon=model.addon,
        posicion_final=model.posicion_final,
        premio_obtenido=model.premio_obtenido,
        observaciones=model.observaciones,
    )


def kill_to_domain(model: KillModel) -> Kill:
    return Kill(
        id=model.id,
        torneo_id=model.torneo_id,
        killer_id=model.killer_id,
        victima_id=model.victima_id,
        momento=model.momento,
        comentario=model.comentario,
    )


def torneo_to_domain(model: TorneoModel) -> Torneo:
    participaciones = {
        p.jugador_id: participacion_to_domain(p) for p in model.participaciones
    }
    kills = [kill_to_domain(k) for k in model.kills]
    return Torneo(
        id=model.id,
        fecha=model.fecha,
        lugar=model.lugar,
        buy_in=model.buy_in,
        estado=model.estado,
        tipo_finalizacion=model.tipo_finalizacion,
        observaciones=model.observaciones,
        participaciones=participaciones,
        kills=kills,
    )


def torneo_to_model(entity: Torneo) -> TorneoModel:
    model = TorneoModel(
        id=entity.id,
        fecha=entity.fecha,
        lugar=entity.lugar,
        buy_in=entity.buy_in,
        estado=entity.estado,
        tipo_finalizacion=entity.tipo_finalizacion,
        observaciones=entity.observaciones,
    )
    model.participaciones = [
        ParticipacionModel(
            id=p.id,
            jugador_id=p.jugador_id,
            torneo_id=entity.id,
            buy_in_pagado=p.buy_in_pagado,
            cantidad_rebuys=p.cantidad_rebuys,
            addon=p.addon,
            posicion_final=p.posicion_final,
            premio_obtenido=p.premio_obtenido,
            observaciones=p.observaciones,
        )
        for p in entity.participaciones.values()
    ]
    model.kills = [
        KillModel(
            id=k.id,
            torneo_id=entity.id,
            killer_id=k.killer_id,
            victima_id=k.victima_id,
            momento=k.momento,
            comentario=k.comentario,
        )
        for k in entity.kills
    ]
    return model


def comentario_to_domain(model: ComentarioModel) -> Comentario:
    return Comentario(
        id=model.id,
        publicacion_id=model.publicacion_id,
        autor_id=model.autor_id,
        contenido=model.contenido,
        creado_en=model.creado_en,
        comentario_padre_id=model.comentario_padre_id,
    )


def reaccion_to_domain(model: ReaccionModel) -> Reaccion:
    return Reaccion(
        id=model.id,
        autor_id=model.autor_id,
        tipo=model.tipo,
        objeto_tipo=model.objeto_tipo,
        objeto_id=model.objeto_id,
    )


def publicacion_to_domain(model: PublicacionModel) -> Publicacion:
    return Publicacion(
        id=model.id,
        torneo_id=model.torneo_id,
        creado_en=model.creado_en,
        comentarios=[comentario_to_domain(c) for c in model.comentarios],
        reacciones=[reaccion_to_domain(r) for r in model.reacciones],
    )


def publicacion_to_model(entity: Publicacion) -> PublicacionModel:
    model = PublicacionModel(
        id=entity.id,
        torneo_id=entity.torneo_id,
        creado_en=entity.creado_en,
    )
    model.comentarios = [
        ComentarioModel(
            id=c.id,
            publicacion_id=entity.id,
            autor_id=c.autor_id,
            contenido=c.contenido,
            creado_en=c.creado_en,
            comentario_padre_id=c.comentario_padre_id,
        )
        for c in entity.comentarios
    ]
    model.reacciones = [
        ReaccionModel(
            id=r.id,
            autor_id=r.autor_id,
            tipo=r.tipo,
            objeto_tipo=r.objeto_tipo,
            objeto_id=r.objeto_id,
            publicacion_id=entity.id,
        )
        for r in entity.reacciones
    ]
    return model
