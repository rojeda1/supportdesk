from redis import Redis
from app.core.config import settings

def worker_health() -> dict:
    r = Redis.from_url(settings.REDIS_URL)
    # si puede ping, worker “podría” trabajar
    return {"redis": bool(r.ping())}
