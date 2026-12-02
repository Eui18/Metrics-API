from contextlib import asynccontextmanager

from fastapi import FastAPI

from controllers.metricas_controller import router
from database import Base, engine
from models.evento import Evento  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Metrics API",
    description="API para registrar y consultar métricas de navegación de sitios web.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/")
def inicio():
    return {"mensaje": "Metrics API funcionando"}


@app.get("/api/health")
def health():
    return {"status": "ok"}
