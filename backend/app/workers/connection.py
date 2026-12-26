from redis import Redis
from rq import Queue

from app.core.config import get_settings


DOCUMENT_QUEUE_NAME = "document-processing"


def get_redis_connection() -> Redis:
    settings = get_settings()

    return Redis.from_url(
        settings.redis_url,
        decode_responses=False,
    )


def get_document_queue() -> Queue:
    redis = get_redis_connection()

    return Queue(
        name=DOCUMENT_QUEUE_NAME,
        connection=redis,
    )