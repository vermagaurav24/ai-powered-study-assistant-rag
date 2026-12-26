from app.features.retrieval.embeddings import (
    EmbeddingService,
)


def test_embedding_dimension():

    service = EmbeddingService()

    vector = service.embed_text(
        "Neural networks are machine learning models."
    )

    assert len(vector) == 384