from uuid import uuid4

from app.features.documents.chunking.service import (
    ChunkingService,
)
from app.features.documents.extractors.schemas import (
    ExtractedDocument,
    ExtractedPage,
)


def test_chunk_document():

    document_id = uuid4()

    extracted = ExtractedDocument(
        pages=[
            ExtractedPage(
                page_number=1,
                text=(
                    "Machine learning is a field of "
                    "artificial intelligence.\n\n"
                    "Supervised learning uses labeled data.\n\n"
                    "Neural networks are widely used."
                ),
            )
        ]
    )

    service = ChunkingService(
        parent_chunk_size=80,
        child_chunk_size=40,
        child_chunk_overlap=10,
    )

    parents, children = service.chunk_document(
        document_id=document_id,
        owner_id=uuid4(),
        extracted_document=extracted,
        filename="test.pdf",
    )

    assert len(parents) > 0
    assert len(children) > 1

    assert all(
        parent.document_id == document_id
        for parent in parents
    )

    assert all(
        child.document_id == document_id
        for child in children
    )