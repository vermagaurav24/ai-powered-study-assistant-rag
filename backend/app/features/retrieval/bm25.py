from dataclasses import dataclass
from uuid import UUID

from rank_bm25 import BM25Okapi


@dataclass
class BM25Document:
    chunk_id: UUID
    parent_id: UUID

    document_id: UUID
    owner_id: UUID

    page_number: int
    chunk_index: int

    text: str

    subject: str | None
    chapter: str | None
    author: str | None
    tags: list[str]


class BM25Service:

    def search(
        self,
        query: str,
        documents: list[BM25Document],
        top_k: int,
    ) -> list[tuple[BM25Document, float]]:

        if not documents:
            return []

        tokenized_documents = [
            self._tokenize(document.text)
            for document in documents
        ]

        index = BM25Okapi(
            tokenized_documents
        )

        query_tokens = self._tokenize(query)

        scores = index.get_scores(
            query_tokens
        )

        ranked_indexes = sorted(
            range(len(scores)),
            key=lambda index: scores[index],
            reverse=True,
        )[:top_k]

        return [
            (
                documents[index],
                float(scores[index]),
            )
            for index in ranked_indexes
            if scores[index] > 0
        ]

    @staticmethod
    def _tokenize(
        text: str,
    ) -> list[str]:

        return text.lower().split()