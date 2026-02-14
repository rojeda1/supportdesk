from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.shared.db.session import get_db
from app.modules.auth.api.deps import get_current_user
from app.core.errors import AppError
from app.shared.audit.models import AuditLogModel

router = APIRouter()

@router.get("/audit")
async def list_audit(db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    if user.role != "ADMIN":
        raise AppError("Solo ADMIN", 403, "forbidden")
    res = await db.execute(select(AuditLogModel).order_by(AuditLogModel.id.desc()).limit(100))
    rows = res.scalars().all()
    return [
        {
            "id": r.id,
            "actor_id": r.actor_id,
            "action": r.action,
            "entity": r.entity,
            "entity_id": r.entity_id,
            "meta_json": r.meta_json,
            "created_at": str(r.created_at),
        }
        for r in rows
    ]
