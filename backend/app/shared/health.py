from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from redis import Redis
from app.core.config import settings

async def db_ok(db: AsyncSession) -> bool:
    try:
        await db.execute(text("SELECT 1"))
        return True
    except Exception:
        return False

def redis_ok() -> bool:
    try:
        r = Redis.from_url(settings.REDIS_URL)
        return r.ping()
    except Exception:
        return False
