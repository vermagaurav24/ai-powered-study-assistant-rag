import hashlib
import json

from app.core.redis import RedisService
# from app.features.retrieval.cache import (
#     RetrievalCache,
# )


class RetrievalCache:

    def __init__(
        self,
        redis: RedisService,
    ) -> None:

        self.redis = redis

    @staticmethod
    def build_key(
        *,
        owner_id: str,
        query: str,
        top_k: int,
        document_id: str | None,
        subject: str | None,
        chapter: str | None,
        author: str | None,
        tags: list[str],
    ) -> str:

        payload = {
            "owner_id": owner_id,
            "query": query.strip().lower(),
            "top_k": top_k,
            "document_id": document_id,
            "subject": subject,
            "chapter": chapter,
            "author": author,
            "tags": sorted(tags),
        }

        serialized = json.dumps(
            payload,
            sort_keys=True,
            separators=(",", ":"),
        )

        digest = hashlib.sha256(
            serialized.encode("utf-8")
        ).hexdigest()

        return f"retrieval:{digest}"

    async def get(
        self,
        key: str,
    ) -> list[dict] | None:

        cached = await self.redis.get(key)

        if cached is None:
            return None

        return json.loads(cached)

    async def set(
        self,
        key: str,
        results: list[dict],
        ttl: int,
    ) -> None:

        await self.redis.set(
            key,
            json.dumps(results),
            ttl=ttl,
        )

    async def clear_all(self) -> None:

        keys = []

        async for key in self.redis.client.scan_iter(
            match="retrieval:*"
        ):
            keys.append(key)

        if keys:
            await self.redis.client.delete(
                *keys
            )

def get_retrieval_cache() -> RetrievalCache:
    return RetrievalCache(
        redis=RedisService()
    )