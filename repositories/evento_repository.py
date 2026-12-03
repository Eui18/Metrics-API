from sqlalchemy import func, select
from sqlalchemy.orm import Session
from models.evento import Evento

class EventoRepository:

    def crear(self, db: Session, datos: dict) -> Evento:
        evento = Evento(**datos)

        db.add(evento)
        db.commit()
        db.refresh(evento)

        return evento

    def listar_por_sitio(
        self,
        db: Session,
        site_id: str,
        limit: int = 100,
    ):
        statement = (
            select(Evento)
            .where(Evento.site_id == site_id)
            .order_by(Evento.created_at.desc())
            .limit(limit)
        )

        return list(db.scalars(statement).all())

    def contar_eventos(self, db: Session, site_id: str) -> int:
        statement = select(
            func.count(Evento.id)
        ).where(
            Evento.site_id == site_id
        )

        return db.scalar(statement) or 0

    def contar_visitas(self, db: Session, site_id: str) -> int:
        statement = select(
            func.count(Evento.id)
        ).where(
            Evento.site_id == site_id,
            Evento.event_type == "page_view",
        )

        return db.scalar(statement) or 0

    def paginas_mas_visitadas(
        self,
        db: Session,
        site_id: str,
        limit: int = 10,
    ):
        statement = (
            select(
                Evento.page_path,
                func.count(Evento.id).label("visitas"),
            )
            .where(
                Evento.site_id == site_id,
                Evento.event_type == "page_view",
            )
            .group_by(Evento.page_path)
            .order_by(func.count(Evento.id).desc())
            .limit(limit)
        )

        return db.execute(statement).all()

    def evolucion_diaria(
        self,
        db: Session,
        site_id: str,
        limit: int = 30,
    ):
        dia_expr = func.date(Evento.created_at)

        statement = (
            select(
                dia_expr.label("date"),
                func.count(Evento.id).label("visitas"),
            )
            .where(
                Evento.site_id == site_id,
                Evento.event_type == "page_view",
            )
            .group_by(dia_expr)
            .order_by(dia_expr.desc())
            .limit(limit)
        )

        rows = db.execute(statement).all()

        return list(reversed(rows))