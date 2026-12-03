from sqlalchemy.orm import Session

from repositories.evento_repository import EventoRepository


class MetricasService:
    def __init__(self):
        self.repository = EventoRepository()

    def registrar_evento(self, db: Session, datos: dict):
        return self.repository.crear(db, datos)

    def listar_eventos(self, db: Session, site_id: str, limit: int = 100):
        return self.repository.listar_por_sitio(db, site_id, limit)

    def obtener_resumen(self, db: Session, site_id: str):
        return {
            "site_id": site_id,
            "total_visitas": self.repository.contar_visitas(db, site_id),
            "total_eventos": self.repository.contar_eventos(db, site_id),
        }

    def obtener_paginas(self, db: Session, site_id: str, limit: int = 10):
        rows = self.repository.paginas_mas_visitadas(db, site_id, limit)
        return [{"page_path": row.page_path, "visitas": row.visitas} for row in rows]

    def obtener_evolucion(self, db: Session, site_id: str, limit: int = 30):
        rows = self.repository.evolucion_diaria(db, site_id, limit)
        return [{"date": str(row.date), "visitas": row.visitas} for row in rows]