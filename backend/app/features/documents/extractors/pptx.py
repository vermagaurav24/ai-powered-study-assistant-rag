from pathlib import Path

from pptx import Presentation

from app.features.documents.extractors.base import (
    DocumentExtractor,
)
from app.features.documents.extractors.schemas import (
    ExtractedDocument,
    ExtractedPage,
)


class PPTXExtractor(DocumentExtractor):

    async def extract(
        self,
        file_path: Path,
    ) -> ExtractedDocument:

        presentation = Presentation(
            str(file_path)
        )

        pages: list[ExtractedPage] = []

        for slide_number, slide in enumerate(
            presentation.slides,
            start=1,
        ):
            slide_text: list[str] = []

            for shape in slide.shapes:

                if not hasattr(shape, "text"):
                    continue

                text = shape.text.strip()

                if text:
                    slide_text.append(text)

            text = "\n".join(
                slide_text
            ).strip()

            if not text:
                continue

            pages.append(
                ExtractedPage(
                    page_number=slide_number,
                    text=text,
                )
            )

        return ExtractedDocument(
            pages=pages
        )