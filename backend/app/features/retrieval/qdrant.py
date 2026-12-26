from uuid import UUID

from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models

from app.core.config import get_settings
from app.features.documents.chunking.models import (
    DocumentChunk,
)


class QdrantService:

    def __init__(self):

        settings = get_settings()

        self.client = AsyncQdrantClient(
            url=settings.qdrant_url
        )

        self.collection_name = (
            "document_chunks"
        )

        self.parent_collection_name = (
            "document_parents"
        )
    
    
    async def ensure_collection(self):
        collections = await self.client.get_collections()

        existing_names = {
            collection.name
            for collection in collections.collections
        }

        if self.collection_name not in existing_names:
            await self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=384,
                    distance=models.Distance.COSINE,
                ),
            )

        # Refresh the list before checking the parent collection.
        collections = await self.client.get_collections()

        existing_names = {
            collection.name
            for collection in collections.collections
        }

        if self.parent_collection_name not in existing_names:
            await self.client.create_collection(
                collection_name=self.parent_collection_name,
                vectors_config=models.VectorParams(
                    size=1,
                    distance=models.Distance.COSINE,
                ),
            )


        # parent_exists = any(
        #     collection.name
        #     == self.parent_collection_name
        #     for collection in collections.collections
        # )

        # if not parent_exists:

        #     await self.client.create_collection(
        #         collection_name=(
        #             self.parent_collection_name
        #         ),
        #         vectors_config=models.VectorParams(
        #             size=1,
        #             distance=models.Distance.COSINE,
        #         ),
        #     )

    async def upsert_chunks(
        self,
        chunks: list[DocumentChunk],
        vectors: list[list[float]],
    ):

        points = []

        for chunk, vector in zip(
            chunks,
            vectors,
        ):

            points.append(
                models.PointStruct(
                    id=str(chunk.chunk_id),
                    vector=vector,
                    payload={
                        "parent_id": str(chunk.parent_id),
                        "document_id": str(chunk.document_id),
                        "owner_id": str(chunk.owner_id),

                        "filename": chunk.filename,

                        "chunk_index": chunk.chunk_index,
                        "page_number": chunk.page_number,

                        "text": chunk.text,
                        "token_count": chunk.token_count,

                        "subject": chunk.subject,
                        "chapter": chunk.chapter,
                        "author": chunk.author,
                        "tags": chunk.tags,

                        "document_status": "indexed",
                    },
                )
            )

        if not points:
            return

        await self.client.upsert(
            collection_name=(
                self.collection_name
            ),
            points=points,
        )


    async def search(
        self,
        query_vector: list[float],
        top_k: int,
        owner_id: str,
        document_id: str | None = None,
        subject: str | None = None,
        chapter: str | None = None,
        author: str | None = None,
        tags: list[str] | None = None,
        score_threshold: float | None = None,
    ):
        filters = [
            models.FieldCondition(
                key="owner_id",
                match=models.MatchValue(
                    value=owner_id
                ),
            )
        ]

        if document_id:
            filters.append(
                models.FieldCondition(
                    key="document_id",
                    match=models.MatchValue(
                        value=document_id
                    ),
                )
            )

        if subject:
            filters.append(
                models.FieldCondition(
                    key="subject",
                    match=models.MatchValue(
                        value=subject
                    ),
                )
            )

        if chapter:
            filters.append(
                models.FieldCondition(
                    key="chapter",
                    match=models.MatchValue(
                        value=chapter
                    ),
                )
            )

        if author:
            filters.append(
                models.FieldCondition(
                    key="author",
                    match=models.MatchValue(
                        value=author
                    ),
                )
            )

        if tags:
            for tag in tags:
                filters.append(
                    models.FieldCondition(
                        key="tags",
                        match=models.MatchValue(
                            value=tag
                        ),
                    )
                )

        query_filter = models.Filter(
            must=filters
        )

        result = await self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            query_filter=query_filter,
            limit=top_k,
            score_threshold=score_threshold,
            with_payload=True,
        )

        return result.points


    async def close(self):
    
        await self.client.close()


    async def get_chunks_for_owner(
        self,
        owner_id: str,
        document_id: str | None = None,
        subject: str | None = None,
        chapter: str | None = None,
        author: str | None = None,
        tags: list[str] | None = None,
    ) -> list[dict]:

        conditions = [
            models.FieldCondition(
                key="owner_id",
                match=models.MatchValue(
                    value=owner_id
                ),
            ),
            models.FieldCondition(
                key="document_status",
                match=models.MatchValue(
                    value="indexed"
                ),
            ),
        ]

        if document_id:
            conditions.append(
                models.FieldCondition(
                    key="document_id",
                    match=models.MatchValue(
                        value=document_id
                    ),
                )
            )

        if subject:
            conditions.append(
                models.FieldCondition(
                    key="subject",
                    match=models.MatchValue(
                        value=subject
                    ),
                )
            )

        if chapter:
            conditions.append(
                models.FieldCondition(
                    key="chapter",
                    match=models.MatchValue(
                        value=chapter
                    ),
                )
            )

        if author:
            conditions.append(
                models.FieldCondition(
                    key="author",
                    match=models.MatchValue(
                        value=author
                    ),
                )
            )

        if tags:
            for tag in tags:
                conditions.append(
                    models.FieldCondition(
                        key="tags",
                        match=models.MatchValue(
                            value=tag
                        ),
                    )
                )

        query_filter = models.Filter(
            must=conditions
        )

        points, _ = await self.client.scroll(
            collection_name=self.collection_name,
            scroll_filter=query_filter,
            limit=10000,
            with_payload=True,
        )

        results = []

        for point in points:

            payload = point.payload or {}

            results.append(
                {
                    "chunk_id": point.id,

                    "parent_id": payload[
                        "parent_id"
                    ],

                    "document_id": payload[
                        "document_id"
                    ],

                    "owner_id": payload[
                        "owner_id"
                    ],

                    "filename": payload.get(
                        "filename",
                        "Unknown document",
                    ),

                    "page_number": payload.get(
                        "page_number",
                        0,
                    ),

                    "chunk_index": payload.get(
                        "chunk_index",
                        0,
                    ),

                    "text": payload.get(
                        "text",
                        "",
                    ),

                    "subject": payload.get(
                        "subject"
                    ),

                    "chapter": payload.get(
                        "chapter"
                    ),

                    "author": payload.get(
                        "author"
                    ),

                    "tags": payload.get(
                        "tags",
                        [],
                    ),
                }
            )

        return results


    async def upsert_parents(
        self,
        parents,
    ):
        points = []

        for parent in parents:

            points.append(
                models.PointStruct(
                    id=str(parent.parent_id),
                    vector=[0.0],
                    payload={
                        "parent_id": str(parent.parent_id),
                        "document_id": str(parent.document_id),
                        "owner_id": str(parent.owner_id),

                        "parent_index": parent.parent_index,
                        "page_number": parent.page_number,

                        "text": parent.text,

                        "subject": parent.subject,
                        "chapter": parent.chapter,
                        "author": parent.author,
                        "tags": parent.tags,

                        # "document_status": "indexed",
                    },
                )
            )

        if not points:
            return

        await self.client.upsert(
            collection_name=(
                self.parent_collection_name
            ),
            points=points,
        )


    async def get_parent(
        self,
        parent_id: str,
        owner_id: str,
    ):
        points = await self.client.retrieve(
            collection_name=(
                self.parent_collection_name
            ),
            ids=[parent_id],
            with_payload=True,
        )

        if not points:
            return None

        point = points[0]

        payload = point.payload or {}

        if payload.get("owner_id") != owner_id:
            return None

        return payload


    async def delete_document(
        self,
        document_id: str,
        owner_id: str,
    ) -> None:

        await self.client.delete(
            collection_name=self.collection_name,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="document_id",
                            match=models.MatchValue(
                                value=document_id
                            ),
                        ),
                        models.FieldCondition(
                            key="owner_id",
                            match=models.MatchValue(
                                value=owner_id
                            ),
                        ),
                    ]
                )
            ),
        )

        await self.client.delete(
            collection_name=(
                self.parent_collection_name
            ),
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="document_id",
                            match=models.MatchValue(
                                value=document_id
                            ),
                        ),
                        models.FieldCondition(
                            key="owner_id",
                            match=models.MatchValue(
                                value=owner_id
                            ),
                        ),
                    ]
                )
            ),
        )