from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.exceptions import register_exception_handlers
from api.routers import auth, estadisticas, publicaciones, torneos, usuarios
from infrastructure.database import init_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Sindicato del All In",
    description="API del Sindicato del All In — torneos de poker, estadísticas y feed social.",
    version="0.1.0",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.include_router(auth.router, prefix="/api")
app.include_router(usuarios.router, prefix="/api")
app.include_router(torneos.router, prefix="/api")
app.include_router(publicaciones.router, prefix="/api")
app.include_router(estadisticas.router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}
