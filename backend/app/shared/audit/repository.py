import json
from sqlalchemy.ext.asyncio import AsyncSession
from app.shared.audit.models import AuditLogModel

class AuditRepository:
    async def log(self, db: AsyncSession, actor_id: int, action: str, entity: str, entity_id: int, meta: dict | None = None):
        meta = meta or {}
        row = AuditLogModel(
            actor_id=actor_id,
            action=action,
            entity=entity,
            entity_id=entity_id,
            meta_json=json.dumps(meta, ensure_ascii=False),
        )
        db.add(row)
        await db.commit()
        return row
