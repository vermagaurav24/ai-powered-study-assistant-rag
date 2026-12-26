import re
from uuid import UUID, uuid4

from app.features.documents.chunking.models import (
    DocumentChunk,
    DocumentParentChunk,
)


class ChunkingService:

    def __init__(
        self,
        parent_chunk_size: int = 2400,
        child_chunk_size: int = 800,
        child_chunk_overlap: int = 120,
    ):
        self.parent_chunk_size = parent_chunk_size
        self.child_chunk_size = child_chunk_size
        self.child_chunk_overlap = child_chunk_overlap

    def chunk_document(
        self,
        document_id: UUID,
        owner_id: UUID,
        extracted_document,
        filename: str,
        subject: str | None = None,
        chapter: str | None = None,
        author: str | None = None,
        tags: list[str] | None = None,
    )-> tuple[
            list[DocumentParentChunk],
            list[DocumentChunk],
        ]:

        tags = tags or []

        parents: list[DocumentParentChunk] = []
        children: list[DocumentChunk] = []

        parent_index = 0
        child_index = 0

        for page in extracted_document.pages:

            text = self._clean_text(
                page.text
            )

            if not text:
                continue

            page_parents = self._split_text(
                text,
                self.parent_chunk_size,
                0,
            )

            for parent_text in page_parents:

                parent = DocumentParentChunk(
                    parent_id=uuid4(),
                    document_id=document_id,
                    owner_id=owner_id,

                    filename=filename,

                    parent_index=parent_index,
                    page_number=page.page_number,
                    text=parent_text,

                    subject=subject,
                    chapter=chapter,
                    author=author,
                    tags=tags,
                )

                parents.append(parent)

                child_texts = self._split_text(
                    parent_text,
                    self.child_chunk_size,
                    self.child_chunk_overlap,
                )

                for child_text in child_texts:

                    children.append(
                        DocumentChunk(
                            chunk_id=uuid4(),
                            parent_id=parent.parent_id,

                            document_id=document_id,
                            owner_id=owner_id,

                            filename=filename,

                            chunk_index=child_index,
                            page_number=page.page_number,

                            text=child_text,
                            token_count=self._estimate_tokens(
                                child_text
                            ),

                            subject=subject,
                            chapter=chapter,
                            author=author,
                            tags=tags,
                        )
                    )

                    child_index += 1

                parent_index += 1

        return parents, children

    @staticmethod
    def _clean_text(
        text: str,
    ) -> str:

        text = re.sub(
            r"\s+",
            " ",
            text,
        )

        return text.strip()

    @staticmethod
    def _split_text(
        text: str,
        chunk_size: int,
        overlap: int,
    ) -> list[str]:

        if len(text) <= chunk_size:
            return [text]

        chunks = []

        start = 0
        text_length = len(text)

        while start < text_length:

            end = min(
                start + chunk_size,
                text_length,
            )

            chunk = text[start:end].strip()

            if chunk:
                chunks.append(chunk)

            if end >= text_length:
                break

            start = max(
                end - overlap,
                start + 1,
            )

        return chunks

    @staticmethod
    def _estimate_tokens(
        text: str,
    ) -> int:

        return max(
            1,
            len(text) // 4,
        )