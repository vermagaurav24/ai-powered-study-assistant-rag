import pytest
from app.features.llm.validator import (
    GroundingValidator,
)


class FakeClient:

    async def generate(self, prompt):
        return """
        {
            "grounded": true,
            "confidence": 0.95,
            "unsupported_claims": []
        }
        """


@pytest.mark.asyncio
async def test_grounding_validator():

    validator = GroundingValidator(
        client=FakeClient()
    )

    result = await validator.validate(
        answer="Photosynthesis converts light energy.",
        context="Photosynthesis converts light energy.",
    )

    assert result.grounded is True
    assert result.confidence == 0.95
    assert result.unsupported_claims == []


class InvalidClient:

    async def generate(self, prompt):
        return "invalid json"


@pytest.mark.asyncio
async def test_grounding_validator_fails_closed():

    validator = GroundingValidator(
        client=InvalidClient()
    )

    result = await validator.validate(
        answer="Unsupported answer.",
        context="Document context.",
    )

    assert result.grounded is False
    assert result.confidence == 0.0