from fastapi import HTTPException, Request

from app.core.redis import RedisService


RATE_LIMIT = 60
WINDOW_SECONDS = 60


async def check_rate_limit(
    request: Request,
    redis: RedisService,
) -> None:

    client_ip = request.client.host

    key = f"rate_limit:{client_ip}"

    current = await redis.get(key)

    if current is None:

        await redis.set(
            key,
            "1",
            ttl=WINDOW_SECONDS,
        )

        return

    count = int(current)

    if count >= RATE_LIMIT:

        raise HTTPException(
            status_code=429,
            detail=(
                "Too many requests. "
                "Please try again later."
            ),
        )

    await redis.incr(key)