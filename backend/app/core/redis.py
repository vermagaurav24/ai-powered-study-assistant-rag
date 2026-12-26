from redis.asyncio import Redis

from app.core.config import get_settings


class RedisService:

    def __init__(self) -> None:
        settings = get_settings()

        self.client = Redis.from_url(
            settings.redis_url,
            decode_responses=True,
        )

    async def get(
        self,
        key: str,
    ) -> str | None:

        return await self.client.get(key)

    async def set(
        self,
        key: str,
        value: str,
        ttl: int,
    ) -> None:

        await self.client.set(
            key,
            value,
            ex=ttl,
        )

    async def incr(
        self,
        key: str,
    ) -> int:

        return await self.client.incr(key)

    async def delete(
        self,
        *keys: str,
    ) -> None:

        if keys:
            await self.client.delete(
                *keys
            )

    async def close(self) -> None:
        await self.client.aclose()