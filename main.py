from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import config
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

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
    max_age=600,
)

app.include_router(router)


@app.get("/")
def inicio():
    return {"mensaje": "Metrics API funcionando"}


@app.get("/api/health")
def health():
    return {"status": "ok"}