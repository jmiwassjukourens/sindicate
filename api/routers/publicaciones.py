from uuid import UUID

from fastapi import APIRouter, Depends

from api.dependencies import get_publicacion_service
from api.schemas import (
    ComentarioCreate,
    ComentarioResponse,
    PublicacionDetalleResponse,
    PublicacionResponse,
    ReaccionCreate,
    ReaccionResponse,
)
from api.serializers import publicacion_detalle_to_response, publicacion_to_response
from application.services import PublicacionService

router = APIRouter(prefix="/publicaciones", tags=["publicaciones"])


@router.get("", response_model=list[PublicacionResponse])
def listar_publicaciones(service: PublicacionService = Depends(get_publicacion_service)):
    return [publicacion_to_response(p) for p in service.listar_publicaciones()]


@router.get("/{publicacion_id}", response_model=PublicacionDetalleResponse)
def obtener_publicacion(
    publicacion_id: UUID, service: PublicacionService = Depends(get_publicacion_service)
):
    return publicacion_detalle_to_response(service.obtener_publicacion(publicacion_id))


@router.get("/torneo/{torneo_id}", response_model=PublicacionDetalleResponse)
def obtener_por_torneo(
    torneo_id: UUID, service: PublicacionService = Depends(get_publicacion_service)
):
    return publicacion_detalle_to_response(service.obtener_por_torneo(torneo_id))


@router.post("/{publicacion_id}/comentarios", response_model=ComentarioResponse, status_code=201)
def agregar_comentario(
    publicacion_id: UUID,
    body: ComentarioCreate,
    service: PublicacionService = Depends(get_publicacion_service),
):
    publicacion = service.agregar_comentario(publicacion_id, **body.model_dump())
    comentario = publicacion.comentarios[-1]
    return ComentarioResponse(
        id=comentario.id,
        publicacion_id=comentario.publicacion_id,
        autor_id=comentario.autor_id,
        contenido=comentario.contenido,
        creado_en=comentario.creado_en,
        comentario_padre_id=comentario.comentario_padre_id,
    )


@router.post("/reacciones", response_model=ReaccionResponse, status_code=201)
def agregar_reaccion(
    body: ReaccionCreate, service: PublicacionService = Depends(get_publicacion_service)
):
    publicacion = service.agregar_reaccion(**body.model_dump())
    reaccion = publicacion.reacciones[-1]
    return ReaccionResponse(
        id=reaccion.id,
        autor_id=reaccion.autor_id,
        tipo=reaccion.tipo,
        objeto_tipo=reaccion.objeto_tipo,
        objeto_id=reaccion.objeto_id,
    )
