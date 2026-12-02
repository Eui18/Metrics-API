from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from database import get_db
from models.schemas import (
    EventoCreate,
    EventoResponse,
    MetricasResumen,
    MetricaPagina,
)
from services.metricas_service import MetricasService

router = APIRouter(prefix="/api/v1", tags=["Métricas"])
service = MetricasService()


@router.post("/events", response_model=EventoResponse, status_code=status.HTTP_201_CREATED)
def registrar_evento(datos: EventoCreate, db: Session = Depends(get_db)):
    return service.registrar_evento(db, datos.model_dump())


@router.get("/sites/{site_id}/events", response_model=list[EventoResponse])
def listar_eventos(
    site_id: str,
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return service.listar_eventos(db, site_id, limit)


@router.get("/sites/{site_id}/metrics", response_model=MetricasResumen)
def obtener_resumen(site_id: str, db: Session = Depends(get_db)):
    return service.obtener_resumen(db, site_id)


@router.get("/sites/{site_id}/pages", response_model=list[MetricaPagina])
def obtener_paginas(
    site_id: str,
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return service.obtener_paginas(db, site_id, limit)
