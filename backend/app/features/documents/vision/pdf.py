import fitz

from app.features.documents.vision.service import (
    VisionService,
)


class PDFVisionProcessor:

    def __init__(
        self,
        vision_service: VisionService,
    ) -> None:

        self.vision_service = vision_service

    async def process_pdf(
        self,
        pdf_bytes: bytes,
    ) -> dict[int, str]:

        document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf",
        )

        results: dict[int, str] = {}

        try:

            for page_number, page in enumerate(
                document,
                start=1,
            ):

                if not self._has_visual_content(
                    page
                ):
                    continue

                image_bytes = self._render_page(
                    page
                )

                description = (
                    await self.vision_service
                    .analyze_image(
                        image_bytes
                    )
                )

                if (
                    description
                    and description
                    != "NO_VISUAL_INFORMATION"
                ):
                    results[
                        page_number
                    ] = description

        finally:
            document.close()

        return results

    @staticmethod
    def _has_visual_content(
        page: fitz.Page,
    ) -> bool:

        images = page.get_images(
            full=True
        )

        drawings = page.get_drawings()

        return bool(
            images or drawings
        )

    @staticmethod
    def _render_page(
        page: fitz.Page,
    ) -> bytes:

        pixmap = page.get_pixmap(
            matrix=fitz.Matrix(1.5, 1.5),
            alpha=False,
        )

        return pixmap.tobytes("jpeg")