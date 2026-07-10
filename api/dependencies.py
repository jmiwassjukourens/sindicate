from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from application.services import (
    EstadisticasService,
    PublicacionService,
    TorneoService,
    UsuarioService,
)
from infrastructure.database import get_session
from infrastructure.repositories import (
    SQLAlchemyPublicacionRepository,
    SQLAlchemyTorneoRepository,
    SQLAlchemyUsuarioRepository,
)


def get_db() -> Generator[Session, None, None]:
    yield from get_session()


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
