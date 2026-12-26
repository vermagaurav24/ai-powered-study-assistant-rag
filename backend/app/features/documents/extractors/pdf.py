from pathlib import Path

from pypdf import PdfReader

from app.features.documents.extractors.base import (
    DocumentExtractor,
)
from app.features.documents.extractors.schemas import (
    ExtractedDocument,
    ExtractedPage,
)
from app.features.documents.ocr.detector import (
    OCRDetector,
)
from app.features.documents.ocr.service import (
    OCRService,
)
from app.features.documents.vision.pdf import (
    PDFVisionProcessor,
)
from app.features.documents.vision.service import (
    VisionService,
)


class PDFExtractor(DocumentExtractor):

    def __init__(self) -> None:
        self.ocr_detector = OCRDetector()
        self.ocr_service = OCRService()

        self.vision_processor = PDFVisionProcessor(
            VisionService()
        )

    async def extract(
        self,
        file_path: Path,
    ) -> ExtractedDocument:

        reader = PdfReader(str(file_path))

        pages: list[ExtractedPage] = []

        for page_number, page in enumerate(
            reader.pages,
            start=1,
        ):
            text = page.extract_text() or ""
            text = text.strip()

            pages.append(
                ExtractedPage(
                    page_number=page_number,
                    text=text,
                )
            )

        page_data = [
            {
                "page_number": page.page_number,
                "text": page.text,
            }
            for page in pages
        ]

        # OCR fallback
        if self.ocr_detector.needs_ocr(
            page_data
        ):
            pdf_bytes = file_path.read_bytes()

            ocr_pages = (
                self.ocr_service.extract_pdf_text(
                    pdf_bytes
                )
            )

            pages = [
                ExtractedPage(
                    page_number=page["page_number"],
                    text=page["text"],
                )
                for page in ocr_pages
                if page["text"].strip()
            ]

        else:
            pages = [
                page
                for page in pages
                if page.text.strip()
            ]

        extracted_document = ExtractedDocument(
            pages=pages
        )


        file_bytes = file_path.read_bytes()

        visual_context = (
            await self.vision_processor
            .process_pdf(file_bytes)
        )

        for page in extracted_document.pages:

            description = visual_context.get(
                page.page_number
            )

            if not description:
                continue

            page.text = (
                f"{page.text}\n\n"
                f"[VISUAL CONTEXT]\n"
                f"{description}"
            )

        return extracted_document


# from pathlib import Path

# from pypdf import PdfReader

# from app.features.documents.extractors.base import (
#     DocumentExtractor,
# )
# from app.features.documents.extractors.schemas import (
#     ExtractedDocument,
#     ExtractedPage,
# )
# from app.features.documents.ocr.detector import (
#     OCRDetector,
# )
# from app.features.documents.ocr.service import (
#     OCRService,
# )
# from app.features.documents.vision.pdf import (
#     PDFVisionProcessor,
# )
# from app.features.documents.vision.service import (
#     VisionService,
# )


# class PDFExtractor(DocumentExtractor):

#     def __init__(self) -> None:
#         self.ocr_detector = OCRDetector()
#         self.ocr_service = OCRService()

#         self.vision_processor = PDFVisionProcessor(
#             VisionService()
#         )

#     def extract(
#         self,
#         file_path: Path,
#     ) -> ExtractedDocument:

#         reader = PdfReader(str(file_path))

#         pages: list[ExtractedPage] = []

#         for page_number, page in enumerate(
#             reader.pages,
#             start=1,
#         ):
#             text = page.extract_text() or ""

#             text = text.strip()

#             pages.append(
#                 ExtractedPage(
#                     page_number=page_number,
#                     text=text,
#                 )
#             )

#         # Check whether normal PDF extraction
#         # produced enough usable text.
#         page_data = [
#             {
#                 "page_number": page.page_number,
#                 "text": page.text,
#             }
#             for page in pages
#         ]

#         if self.ocr_detector.needs_ocr(
#             page_data
#         ):
#             return self._extract_with_ocr(
#                 file_path
#             )

#         # Remove completely empty pages
#         # for normal PDFs.
#         pages = [
#             page
#             for page in pages
#             if page.text.strip()
#         ]

#         return ExtractedDocument(
#             pages=pages
#         )

#     def _extract_with_ocr(
#         self,
#         file_path: Path,
#     ) -> ExtractedDocument:

#         pdf_bytes = file_path.read_bytes()

#         ocr_pages = (
#             self.ocr_service.extract_pdf_text(
#                 pdf_bytes
#             )
#         )

#         pages = [
#             ExtractedPage(
#                 page_number=page["page_number"],
#                 text=page["text"],
#             )
#             for page in ocr_pages
#             if page["text"].strip()
#         ]

#         return ExtractedDocument(
#             pages=pages
#         )
