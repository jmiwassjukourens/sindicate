from abc import ABC, abstractmethod
from datetime import date
from uuid import UUID

from domain.entities import Torneo, Usuario
from domain.social import Publicacion


class UsuarioRepository(ABC):
    @abstractmethod
    def save(self, usuario: Usuario) -> Usuario: ...

    @abstractmethod
    def get_by_id(self, usuario_id: UUID) -> Usuario | None: ...

    @abstractmethod
    def get_by_email(self, email: str) -> Usuario | None: ...

    @abstractmethod
    def list_all(self) -> list[Usuario]: ...


class TorneoRepository(ABC):
    @abstractmethod
    def save(self, torneo: Torneo) -> Torneo: ...

    @abstractmethod
    def get_by_id(self, torneo_id: UUID) -> Torneo | None: ...

    @abstractmethod
    def list_all(self) -> list[Torneo]: ...

    @abstractmethod
    def list_by_date_range(
        self, fecha_desde: date | None = None, fecha_hasta: date | None = None
    ) -> list[Torneo]: ...


class PublicacionRepository(ABC):
    @abstractmethod
    def save(self, publicacion: Publicacion) -> Publicacion: ...

    @abstractmethod
    def get_by_id(self, publicacion_id: UUID) -> Publicacion | None: ...

    @abstractmethod
    def get_by_torneo_id(self, torneo_id: UUID) -> Publicacion | None: ...

    @abstractmethod
    def list_all(self) -> list[Publicacion]: ...
