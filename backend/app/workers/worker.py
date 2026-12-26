from redis import Redis
from rq import Queue
from rq.worker import SimpleWorker

from app.core.config import get_settings
from app.workers.connection import (
    DOCUMENT_QUEUE_NAME,
)


def main():

    settings = get_settings()

    redis = Redis.from_url(
        settings.redis_url,
        decode_responses=False,
    )

    queue = Queue(
        DOCUMENT_QUEUE_NAME,
        connection=redis,
    )

    worker = SimpleWorker(
        [queue],
        connection=redis,
    )

    worker.work()


if __name__ == "__main__":
    main()