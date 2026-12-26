from app.features.llm.client import OllamaClient


class QueryRewriter:

    def __init__(
        self,
        ollama_client: OllamaClient,
    ):
        self.ollama_client = ollama_client

    async def rewrite(
        self,
        query: str,
        history: list[tuple[str, str]],
    ) -> str:

        if not history:
            return query

        history_text = "\n".join(
            f"{role.upper()}: {content}"
            for role, content in history[-6:]
        )

        prompt = f"""
You are a query rewriting component for a
document question-answering system.

Your job is to rewrite the user's latest question
into a standalone search query.

Conversation history:

{history_text}

Latest user question:

{query}

Rules:

1. Resolve references such as:
   it, its, they, them, this, that, these, those.
2. Preserve the user's original meaning.
3. Do not answer the question.
4. Do not add information that isn't present
   in the conversation.
5. Return ONLY the rewritten search query.
6. If the question is already standalone,
   return it unchanged.

Standalone search query:
""".strip()

        rewritten = await self.ollama_client.generate(
            prompt
        )

        return self._clean_response(
            rewritten,
            fallback=query,
        )

    @staticmethod
    def _clean_response(
        response: str,
        fallback: str,
    ) -> str:

        result = response.strip()

        if not result:
            return fallback

        result = result.strip(
            '"'
        ).strip(
            "'"
        )

        return result or fallback