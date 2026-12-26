from dataclasses import dataclass
from uuid import UUID


@dataclass
class RankedChunk:
    chunk_id: UUID
    document_id: UUID
    page_number: int
    chunk_index: int
    text: str
    score: float


def reciprocal_rank_fusion(
    rankings: list[list[UUID]],
    k: int = 60,
) -> dict[UUID, float]:

    scores: dict[UUID, float] = {}

    for ranking in rankings:

        for rank, chunk_id in enumerate(
            ranking,
            start=1,
        ):

            scores[chunk_id] = (
                scores.get(chunk_id, 0.0)
                + 1.0 / (k + rank)
            )

    return scores