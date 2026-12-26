from abc import ABC, abstractmethod
from pathlib import Path

from app.features.documents.extractors.schemas import (
    ExtractedDocument,
)


class DocumentExtractor(ABC):

    @abstractmethod
    async def extract(
        self,
        file_path: Path,
    ) -> ExtractedDocument:
        raise NotImplementedError