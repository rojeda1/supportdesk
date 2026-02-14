from redis import Redis
from app.core.config import settings

def get_redis() -> Redis:
    return Redis.from_url(settings.REDIS_URL)

def mark_once(key: str, ttl_seconds: int = 3600) -> bool:
    """
    Devuelve True si logró marcar (primera vez).
    False si ya estaba marcado (duplicado).
    """
    r = get_redis()
    return bool(r.set(name=key, value="1", nx=True, ex=ttl_seconds))
