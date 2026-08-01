import logging
from datetime import date
from uuid import uuid4

from domain.entities import Usuario
from infrastructure.config import settings
from infrastructure.database import SessionLocal
from infrastructure.repositories import SQLAlchemyUsuarioRepository
from infrastructure.security import hash_password

logger = logging.getLogger(__name__)


def seed_default_admin() -> None:
    if not settings.seed_admin:
        logger.info("Seed admin desactivado (SEED_ADMIN=false).")
        return

    session = SessionLocal()
    try:
        repo = SQLAlchemyUsuarioRepository(session)
        if repo.get_by_email(settings.seed_admin_email):
            logger.info("Seed admin: %s ya existe, no se crea otro.", settings.seed_admin_email)
            return

        repo.save(
            Usuario(
                id=uuid4(),
                nombre=settings.seed_admin_nombre,
                apellido=settings.seed_admin_apellido,
                nickname=settings.seed_admin_nickname,
                email=settings.seed_admin_email,
                password_hash=hash_password(settings.seed_admin_password),
                fecha_ingreso=date.today(),
                es_admin=True,
            )
        )
        session.commit()
        logger.info(
            "Seed admin creado: %s (password en SEED_ADMIN_PASSWORD)",
            settings.seed_admin_email,
        )
    finally:
        session.close()
