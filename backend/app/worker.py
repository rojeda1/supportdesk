from redis import Redis
from rq import Worker, Queue
from app.core.config import settings

def main():
    redis_conn = Redis.from_url(settings.REDIS_URL)

    queue = Queue("default", connection=redis_conn)
    worker = Worker([queue], connection=redis_conn)

    worker.work()

if __name__ == "__main__":
    main()
