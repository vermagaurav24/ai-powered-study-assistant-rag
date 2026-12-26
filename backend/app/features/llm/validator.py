import json
from dataclasses import dataclass

from app.features.llm.client import OllamaClient


@dataclass
class GroundingValidationResult:
    grounded: bool
    confidence: float
    unsupported_claims: list[str]


class GroundingValidator:
    def __init__(self, client: OllamaClient):
        self.client = client

    async def validate(
        self,
        answer: str,
        context: str,
    ) -> GroundingValidationResult:
        prompt = f"""
You are a strict RAG grounding validator.

Your ONLY job is to determine whether the ANSWER is fully supported
by the provided DOCUMENT CONTEXT.

Rules:
- Use ONLY the DOCUMENT CONTEXT.
- Do not use outside knowledge.
- If any factual claim is unsupported, mark grounded as false.
- If the answer says that the information is not available in the
  documents, that is acceptable.
- Do not judge writing quality.
- Do not rewrite the answer.

Return ONLY valid JSON:

{{
  "grounded": true,
  "confidence": 0.0,
  "unsupported_claims": []
}}

DOCUMENT CONTEXT:
{context}

ANSWER:
{answer}
"""

        try:
            raw_response = await self.client.generate(prompt)

            data = json.loads(raw_response)

            grounded = bool(data.get("grounded", False))
            confidence = float(data.get("confidence", 0.0))
            unsupported_claims = data.get("unsupported_claims", [])

            if not isinstance(unsupported_claims, list):
                unsupported_claims = []

            confidence = max(0.0, min(1.0, confidence))

            return GroundingValidationResult(
                grounded=grounded,
                confidence=confidence,
                unsupported_claims=[
                    str(claim) for claim in unsupported_claims
                ],
            )

        except (json.JSONDecodeError, TypeError, ValueError, KeyError):
            # Fail closed: never trust an answer when validation fails.
            return GroundingValidationResult(
                grounded=False,
                confidence=0.0,
                unsupported_claims=["Unable to validate answer grounding."],
            )