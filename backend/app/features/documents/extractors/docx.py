from pathlib import Path

from docx import Document

from app.features.documents.extractors.base import (
    DocumentExtractor,
)
from app.features.documents.extractors.schemas import (
    ExtractedDocument,
    ExtractedPage,
)


class DOCXExtractor(DocumentExtractor):

    async def extract(
        self,
        file_path: Path,
    ) -> ExtractedDocument:

        document = Document(
            str(file_path)
        )

        paragraphs: list[str] = []

        for paragraph in document.paragraphs:
            text = paragraph.text.strip()

            if text:
                paragraphs.append(text)

        text = "\n\n".join(
            paragraphs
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