from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from app.shared.db.base import Base

class AuditLogModel(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)

    actor_id: Mapped[int] = mapped_column(nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(60), nullable=False, index=True)

    entity: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    entity_id: Mapped[int] = mapped_column(nullable=False, index=True)

    # metadata libre en JSON string (simple para empezar)
    meta_json: Mapped[str] = mapped_column(String(4000), nullable=False, default="{}")

    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
