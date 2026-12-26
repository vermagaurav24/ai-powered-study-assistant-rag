from pathlib import Path

from app.features.documents.extractors.base import (
    DocumentExtractor,
)
from app.features.documents.extractors.schemas import (
    ExtractedDocument,
    ExtractedPage,
)


class TXTExtractor(DocumentExtractor):

    async def extract(
        self,
        file_path: Path,
    ) -> ExtractedDocument:

        text = file_path.read_text(
            encoding="utf-8",
            errors="replace",
        ).strip()

        if not text:
            return ExtractedDocument(
                pages=[]
            )

        return ExtractedDocument(
            pages=[
                ExtractedPage(
                    page_number=1,
                    text=text,
                )
            ]
        )