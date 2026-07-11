from collections.abc import Generator
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from application.services import (
    AuthService,
    EstadisticasService,
    PublicacionService,
    TorneoService,
    UnauthorizedError,
    UsuarioService,
)
from domain.entities import Usuario
from infrastructure.database import get_session
from infrastructure.repositories import (
    SQLAlchemyPublicacionRepository,
    SQLAlchemyTorneoRepository,
    SQLAlchemyUsuarioRepository,
)
from infrastructure.security import decode_access_token

bearer_scheme = HTTPBearer()


def get_db() -> Generator[Session, None, None]:
    yield from get_session()


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(SQLAlchemyUsuarioRepository(db))


def get_usuario_service(db: Session = Depends(get_db)) -> UsuarioService:
    return UsuarioService(SQLAlchemyUsuarioRepository(db))


def get_torneo_service(db: Session = Depends(get_db)) -> TorneoService:
    return TorneoService(
        SQLAlchemyTorneoRepository(db),
        SQLAlchemyPublicacionRepository(db),
        SQLAlchemyUsuarioRepository(db),
    )


def get_publicacion_service(db: Session = Depends(get_db)) -> PublicacionService:
    return PublicacionService(
        SQLAlchemyPublicacionRepository(db),
        SQLAlchemyTorneoRepository(db),
        SQLAlchemyUsuarioRepository(db),
    )


def get_estadisticas_service(db: Session = Depends(get_db)) -> EstadisticasService:
    return EstadisticasService(
        SQLAlchemyTorneoRepository(db),
        SQLAlchemyUsuarioRepository(db),
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    auth_service: AuthService = Depends(get_auth_service),
) -> Usuario:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales de autenticación no provistas.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = UUID(payload["sub"])
    except (jwt.PyJWTError, ValueError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    try:
        return auth_service.obtener_usuario_desde_token(user_id)
    except UnauthorizedError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def get_current_admin(usuario: Usuario = Depends(get_current_user)) -> Usuario:
    if not usuario.es_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requieren permisos de administrador.",
        )
    return usuario
