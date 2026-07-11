from uuid import UUID

from fastapi import APIRouter, Depends

from api.dependencies import get_current_admin, get_current_user, get_usuario_service
from api.schemas import UsuarioCreate, UsuarioResponse
from api.serializers import usuario_to_response
from application.services import UsuarioService
from domain.entities import Usuario

router = APIRouter(prefix="/usuarios", tags=["usuarios"])


@router.post("", response_model=UsuarioResponse, status_code=201)
def crear_usuario(
    body: UsuarioCreate,
    _: Usuario = Depends(get_current_admin),
    service: UsuarioService = Depends(get_usuario_service),
):
    usuario = service.crear_usuario(**body.model_dump())
    return usuario_to_response(usuario)


@router.get("", response_model=list[UsuarioResponse])
def listar_usuarios(
    _: Usuario = Depends(get_current_user),
    service: UsuarioService = Depends(get_usuario_service),
):
    return [usuario_to_response(u) for u in service.listar_usuarios()]


@router.get("/{usuario_id}", response_model=UsuarioResponse)
def obtener_usuario(
    usuario_id: UUID,
    _: Usuario = Depends(get_current_user),
    service: UsuarioService = Depends(get_usuario_service),
):
    return usuario_to_response(service.obtener_usuario(usuario_id))
