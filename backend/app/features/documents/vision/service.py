import base64
from urllib import response

import httpx

from app.core.config import get_settings


class VisionService:

    def __init__(self) -> None:
        settings = get_settings()

        self.ollama_url = settings.ollama_base_url.rstrip("/")
        self.model = settings.ollama_vision_model

    async def analyze_image(
        self,
        image_bytes: bytes,
    ) -> str:

        image_base64 = base64.b64encode(
            image_bytes
        ).decode("utf-8")

        prompt = """
Analyze this document page image.

Extract useful information that can help answer
questions about the document.

Focus on:

- diagrams
- charts
- graphs
- tables
- equations
- figures
- labels
- relationships between components
- important visual information

Describe the visual information accurately.

Do not invent information.

If there is no meaningful visual information,
return:

NO_VISUAL_INFORMATION
""".strip()

        payload = {
            "model": self.model,
            "prompt": prompt,
            "images": [image_base64],
            "stream": False,
        }

        timeout = httpx.Timeout(
            connect=10.0,
            read=300.0,
            write=60.0,
            pool=10.0,
        )

        async with httpx.AsyncClient(
            timeout=timeout
        ) as client:

            response = await client.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
            )

            # response.raise_for_status()
            if response.is_error:
                raise RuntimeError(
                    f"Ollama returned HTTP {response.status_code}: "
                    f"{response.text}"
    )

            data = response.json()

        return data.get(
            "response",
            "",
        ).strip()