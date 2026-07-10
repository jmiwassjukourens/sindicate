from fastapi import Request
from fastapi.responses import JSONResponse

from domain.exceptions import DomainError
from application.services import ApplicationError, ConflictError, NotFoundError


def register_exception_handlers(app) -> None:
    @app.exception_handler(DomainError)
    async def domain_error_handler(_: Request, exc: DomainError):
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(NotFoundError)
    async def not_found_handler(_: Request, exc: NotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(ConflictError)
    async def conflict_handler(_: Request, exc: ConflictError):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(ApplicationError)
    async def application_error_handler(_: Request, exc: ApplicationError):
        return JSONResponse(status_code=400, content={"detail": str(exc)})
