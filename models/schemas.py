import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

ProyectoId = Literal["landing", "blog"]
EVENT_TYPE_PATTERN = re.compile(r"^[a-z0-9_]{1,50}$")


class EventoCreate(BaseModel):
    site_id: ProyectoId
    page_path: str = Field(min_length=1, max_length=500)
    event_type: str = Field(default="page_view", min_length=1, max_length=50)

    @field_validator("event_type")
    @classmethod
    def validar_event_type(cls, value: str) -> str:
        value = value.strip().lower()
        if not EVENT_TYPE_PATTERN.fullmatch(value):
            raise ValueError(
                "event_type solo puede contener minúsculas, números y guion bajo"
            )
        return value

    @field_validator("page_path")
    @classmethod
    def validar_ruta(cls, value: str) -> str:
        value = value.strip()
        if not value.startswith("/") or ".." in value:
            raise ValueError("page_path debe comenzar con '/' y no contener '..'")
        return value


class EventoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    site_id: str
    page_path: str
    event_type: str
    created_at: datetime


class MetricasResumen(BaseModel):
    site_id: str
    total_visitas: int
    total_eventos: int


class MetricaPagina(BaseModel):
    page_path: str
    visitas: int


class MetricaDiaria(BaseModel):
    date: str
    visitas: int
