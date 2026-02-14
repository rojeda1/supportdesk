from redis import Redis
from rq import Queue
from app.core.config import settings

def get_queue() -> Queue:
    redis = Redis.from_url(settings.REDIS_URL)
    return Queue("default", connection=redis)
