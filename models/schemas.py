from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator


class EventoCreate(BaseModel):
    site_id: str = Field(min_length=1, max_length=100)
    page_path: str = Field(min_length=1, max_length=500)
    event_type: str = Field(default="page_view", min_length=1, max_length=50)

    @field_validator("site_id", "event_type")
    @classmethod
    def no_vacio(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("El campo no puede estar vacío")
        return value

    @field_validator("page_path")
    @classmethod
    def validar_ruta(cls, value: str) -> str:
        value = value.strip()
        if not value.startswith("/"):
            raise ValueError("page_path debe comenzar con '/'")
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
