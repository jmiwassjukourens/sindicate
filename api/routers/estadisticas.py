from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from api.dependencies import get_current_user, get_estadisticas_service
from api.schemas import EstadisticasResponse, HeadToHeadResponse, LogroResponse, PosicionRankingResponse
from api.serializers import (
    estadisticas_to_response,
    head_to_head_to_response,
    logros_to_response,
    ranking_to_response,
)
from application.services import EstadisticasService
from domain.entities import Usuario
from domain.services.rankings import CriterioRanking

router = APIRouter(prefix="/estadisticas", tags=["estadisticas"])


@router.get("/jugadores/{jugador_id}", response_model=EstadisticasResponse)
def obtener_estadisticas(
    jugador_id: UUID,
    fecha_desde: date | None = Query(None),
    fecha_hasta: date | None = Query(None),
    _: Usuario = Depends(get_current_user),
    service: EstadisticasService = Depends(get_estadisticas_service),
):
    return estadisticas_to_response(
        service.obtener_estadisticas(jugador_id, fecha_desde, fecha_hasta)
    )


@router.get("/rankings/{criterio}", response_model=list[PosicionRankingResponse])
def obtener_ranking(
    criterio: CriterioRanking,
    fecha_desde: date | None = Query(None),
    fecha_hasta: date | None = Query(None),
    _: Usuario = Depends(get_current_user),
    service: EstadisticasService = Depends(get_estadisticas_service),
):
    return ranking_to_response(
        service.obtener_ranking(criterio, fecha_desde, fecha_hasta)
    )


@router.get("/head-to-head/{jugador_a}/{jugador_b}", response_model=HeadToHeadResponse)
def obtener_head_to_head(
    jugador_a: UUID,
    jugador_b: UUID,
    fecha_desde: date | None = Query(None),
    fecha_hasta: date | None = Query(None),
    _: Usuario = Depends(get_current_user),
    service: EstadisticasService = Depends(get_estadisticas_service),
):
    return head_to_head_to_response(
        service.obtener_head_to_head(jugador_a, jugador_b, fecha_desde, fecha_hasta)
    )


@router.get("/jugadores/{jugador_id}/logros", response_model=list[LogroResponse])
def obtener_logros(
    jugador_id: UUID,
    fecha_desde: date | None = Query(None),
    fecha_hasta: date | None = Query(None),
    _: Usuario = Depends(get_current_user),
    service: EstadisticasService = Depends(get_estadisticas_service),
):
    return logros_to_response(
        service.obtener_logros(jugador_id, fecha_desde, fecha_hasta)
    )
