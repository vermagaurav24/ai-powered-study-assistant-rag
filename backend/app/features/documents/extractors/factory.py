from pathlib import Path

from app.features.documents.extractors.base import (
    DocumentExtractor,
)
from app.features.documents.extractors.docx import (
    DOCXExtractor,
)
from app.features.documents.extractors.pdf import (
    PDFExtractor,
)
from app.features.documents.extractors.pptx import (
    PPTXExtractor,
)
from app.features.documents.extractors.txt import (
    TXTExtractor,
)


class ExtractorFactory:

    _extractors: dict[str, type[DocumentExtractor]] = {
        ".pdf": PDFExtractor,
        ".docx": DOCXExtractor,
        ".pptx": PPTXExtractor,
        ".txt": TXTExtractor,
    }

    @classmethod
    def create(
        cls,
        file_path: Path,
    ) -> DocumentExtractor:

        extension = file_path.suffix.lower()

        extractor_class = cls._extractors.get(
            extension
        )

        if not extractor_class:
            raise ValueError(
                f"Unsupported file extension: {extension}"
            )

        return extractor_class()