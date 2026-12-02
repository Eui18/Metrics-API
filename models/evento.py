from datetime import datetime, timezone

from sqlalchemy import DateTime, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Evento(Base):
    __tablename__ = "eventos"
    __table_args__ = (
        Index("ix_eventos_site_created", "site_id", "created_at"),
        Index("ix_eventos_site_page", "site_id", "page_path"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    site_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    page_path: Mapped[str] = mapped_column(String(500), nullable=False)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False, default="page_view")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
