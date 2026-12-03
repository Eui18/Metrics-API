from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from database import get_db
from models.schemas import (
    EventoCreate,
    EventoResponse,
    MetricaDiaria,
    MetricaPagina,
    MetricasResumen,
    ProyectoId,
)
from seguridad import check_rate_limit, verify_admin_api_key, verify_event_origin
from services.metricas_service import MetricasService

router = APIRouter(prefix="/api/v1", tags=["Métricas"])
service = MetricasService()


@router.post(
    "/events",
    response_model=EventoResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_event_origin), Depends(check_rate_limit)],
)
def registrar_evento(datos: EventoCreate, db: Session = Depends(get_db)):
    """Recepción pública de eventos desde la landing y el blog (sin login administrativo)."""
    return service.registrar_evento(db, datos.model_dump())


@router.get(
    "/projects/{project_id}/events",
    response_model=list[EventoResponse],
    dependencies=[Depends(verify_admin_api_key)],
)
def listar_eventos(
    project_id: ProyectoId,
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return service.listar_eventos(db, project_id, limit)


@router.get(
    "/projects/{project_id}/metrics",
    response_model=MetricasResumen,
    dependencies=[Depends(verify_admin_api_key)],
)
def obtener_resumen(project_id: ProyectoId, db: Session = Depends(get_db)):
    return service.obtener_resumen(db, project_id)


@router.get(
    "/projects/{project_id}/pages",
    response_model=list[MetricaPagina],
    dependencies=[Depends(verify_admin_api_key)],
)
def obtener_paginas(
    project_id: ProyectoId,
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return service.obtener_paginas(db, project_id, limit)


@router.get(
    "/projects/{project_id}/timeline",
    response_model=list[MetricaDiaria],
    dependencies=[Depends(verify_admin_api_key)],
)
def obtener_evolucion(
    project_id: ProyectoId,
    limit: int = Query(default=30, ge=1, le=90),
    db: Session = Depends(get_db),
):
    return service.obtener_evolucion(db, project_id, limit)
