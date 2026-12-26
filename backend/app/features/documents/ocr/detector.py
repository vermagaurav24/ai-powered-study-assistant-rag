class OCRDetector:

    MIN_TOTAL_TEXT_LENGTH = 100
    MIN_PAGE_TEXT_LENGTH = 20

    def needs_ocr(
        self,
        pages: list[dict],
    ) -> bool:

        if not pages:
            return True

        total_text = sum(
            len(
                page.get("text", "").strip()
            )
            for page in pages
        )

        if total_text < self.MIN_TOTAL_TEXT_LENGTH:
            return True

        pages_with_text = sum(
            1
            for page in pages
            if len(
                page.get("text", "").strip()
            ) >= self.MIN_PAGE_TEXT_LENGTH
        )

        return (
            pages_with_text / len(pages)
        ) < 0.30