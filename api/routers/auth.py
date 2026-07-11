from uuid import UUID

from fastapi import APIRouter, Depends

from api.dependencies import get_auth_service, get_current_user
from api.schemas import LoginRequest, TokenResponse, UsuarioRegistro, UsuarioResponse
from api.serializers import usuario_to_response
from application.services import AuthService
from domain.entities import Usuario

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=201)
def registrar(body: UsuarioRegistro, service: AuthService = Depends(get_auth_service)):
    auth = service.registrar(**body.model_dump())
    return TokenResponse(
        access_token=auth.access_token,
        token_type=auth.token_type,
        usuario=usuario_to_response(auth.usuario),
    )


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, service: AuthService = Depends(get_auth_service)):
    auth = service.iniciar_sesion(**body.model_dump())
    return TokenResponse(
        access_token=auth.access_token,
        token_type=auth.token_type,
        usuario=usuario_to_response(auth.usuario),
    )


@router.get("/me", response_model=UsuarioResponse)
def me(usuario: Usuario = Depends(get_current_user)):
    return usuario_to_response(usuario)
