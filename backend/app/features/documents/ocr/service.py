import io

import fitz
import pytesseract
from PIL import Image


class OCRService:

    def extract_pdf_text(
        self,
        pdf_bytes: bytes,
    ) -> list[dict]:

        pages = []

        document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf",
        )

        try:
            for page_number, page in enumerate(
                document,
                start=1,
            ):
                pixmap = page.get_pixmap(
                    matrix=fitz.Matrix(2, 2),
                    alpha=False,
                )

                image = Image.open(
                    io.BytesIO(
                        pixmap.tobytes("png")
                    )
                )

                text = pytesseract.image_to_string(
                    image,
                    lang="eng",
                ).strip()

                pages.append(
                    {
                        "page_number": page_number,
                        "text": text,
                    }
                )

        finally:
            document.close()

        return pages