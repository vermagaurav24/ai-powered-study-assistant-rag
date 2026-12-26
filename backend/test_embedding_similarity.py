import numpy as np

from app.features.retrieval.embeddings import (
    EmbeddingService,
)


service = EmbeddingService()

a = service.embed_text(
    "Neural networks are used for deep learning."
)

b = service.embed_text(
    "Deep learning commonly uses neural networks."
)

c = service.embed_text(
    "The capital of France is Paris."
)


def cosine_similarity(
    x,
    y,
):
    return np.dot(x, y)


print(
    "Similar sentences:",
    cosine_similarity(a, b),
)

print(
    "Unrelated sentences:",
    cosine_similarity(a, c),
)