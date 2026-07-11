from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from api.dependencies import get_current_admin, get_current_user, get_torneo_service
from api.schemas import (
    ActualizarResultadosRequest,
    CorregirTorneoRequest,
    FinalizarTorneoRequest,
    KillCreate,
    ParticipanteCreate,
    TorneoConPublicacionResponse,
    TorneoCreate,
    TorneoResponse,
)
from api.serializers import publicacion_to_response, torneo_to_response
from application.services import ResultadoParticipacionInput, TorneoService
from domain.entities import Usuario

router = APIRouter(prefix="/torneos", tags=["torneos"])


@router.post("", response_model=TorneoConPublicacionResponse, status_code=201)
def crear_torneo(
    body: TorneoCreate,
    _: Usuario = Depends(get_current_admin),
    service: TorneoService = Depends(get_torneo_service),
):
    torneo, publicacion = service.crear_torneo(**body.model_dump())
    return TorneoConPublicacionResponse(
        torneo=torneo_to_response(torneo),
        publicacion=publicacion_to_response(publicacion),
    )


@router.get("", response_model=list[TorneoResponse])
def listar_torneos(
    fecha_desde: date | None = Query(None),
    fecha_hasta: date | None = Query(None),
    _: Usuario = Depends(get_current_user),
    service: TorneoService = Depends(get_torneo_service),
):
    return [torneo_to_response(t) for t in service.listar_torneos(fecha_desde, fecha_hasta)]


@router.get("/{torneo_id}", response_model=TorneoResponse)
def obtener_torneo(
    torneo_id: UUID,
    _: Usuario = Depends(get_current_user),
    service: TorneoService = Depends(get_torneo_service),
):
    return torneo_to_response(service.obtener_torneo(torneo_id))


@router.post("/{torneo_id}/iniciar", response_model=TorneoResponse)
def iniciar_torneo(
    torneo_id: UUID,
    _: Usuario = Depends(get_current_admin),
    service: TorneoService = Depends(get_torneo_service),
):
    return torneo_to_response(service.iniciar_torneo(torneo_id))


@router.post("/{torneo_id}/cancelar", response_model=TorneoResponse)
def cancelar_torneo(
    torneo_id: UUID,
    _: Usuario = Depends(get_current_admin),
    service: TorneoService = Depends(get_torneo_service),
):
    return torneo_to_response(service.cancelar_torneo(torneo_id))


@router.post("/{torneo_id}/participantes", response_model=TorneoResponse)
def agregar_participante(
    torneo_id: UUID,
    body: ParticipanteCreate,
    _: Usuario = Depends(get_current_admin),
    service: TorneoService = Depends(get_torneo_service),
):
    torneo = service.agregar_participante(torneo_id, **body.model_dump())
    return torneo_to_response(torneo)


@router.post("/{torneo_id}/kills", response_model=TorneoResponse)
def registrar_kill(
    torneo_id: UUID,
    body: KillCreate,
    _: Usuario = Depends(get_current_admin),
    service: TorneoService = Depends(get_torneo_service),
):
    torneo = service.registrar_kill(torneo_id, **body.model_dump())
    return torneo_to_response(torneo)


@router.put("/{torneo_id}/resultados", response_model=TorneoResponse)
def actualizar_resultados(
    torneo_id: UUID,
    body: ActualizarResultadosRequest,
    _: Usuario = Depends(get_current_admin),
    service: TorneoService = Depends(get_torneo_service),
):
    resultados = [ResultadoParticipacionInput(**r.model_dump()) for r in body.resultados]
    return torneo_to_response(service.actualizar_resultados(torneo_id, resultados))


@router.post("/{torneo_id}/finalizar", response_model=TorneoResponse)
def finalizar_torneo(
    torneo_id: UUID,
    body: FinalizarTorneoRequest,
    _: Usuario = Depends(get_current_admin),
    service: TorneoService = Depends(get_torneo_service),
):
    resultados = (
        [ResultadoParticipacionInput(**r.model_dump()) for r in body.resultados]
        if body.resultados
        else None
    )
    torneo = service.finalizar_torneo(
        torneo_id, tipo=body.tipo, ganador_id=body.ganador_id, resultados=resultados
    )
    return torneo_to_response(torneo)


@router.post("/{torneo_id}/corregir", response_model=TorneoResponse)
def corregir_torneo(
    torneo_id: UUID,
    body: CorregirTorneoRequest,
    _: Usuario = Depends(get_current_admin),
    service: TorneoService = Depends(get_torneo_service),
):
    resultados = (
        [ResultadoParticipacionInput(**r.model_dump()) for r in body.resultados]
        if body.resultados
        else None
    )
    torneo = service.corregir_torneo(
        torneo_id, tipo=body.tipo, ganador_id=body.ganador_id, resultados=resultados
    )
    return torneo_to_response(torneo)
