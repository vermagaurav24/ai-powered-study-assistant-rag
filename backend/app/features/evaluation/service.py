# from datasets import Dataset
# from ragas import evaluate
# from ragas.llms import LangchainLLMWrapper
# from ragas.metrics import (
#     faithfulness,
#     answer_relevancy,
#     context_precision,
# )
# from langchain_ollama import ChatOllama

# from app.core.config import get_settings


# class RAGASEvaluationService:

#     def __init__(self):
#         settings = get_settings()

#         self.llm = LangchainLLMWrapper(
#             ChatOllama(
#                 base_url=settings.ollama_base_url,
#                 model=settings.ollama_model,
#                 temperature=0.0,
#             )
#         )

#     def evaluate_answer(
#         self,
#         question: str,
#         answer: str,
#         contexts: list[str],
#         reference: str,
#     ) -> dict:

#         dataset = Dataset.from_dict(
#             {
#                 "user_input": [question],
#                 "response": [answer],
#                 "retrieved_contexts": [contexts],
#                 "reference": [reference],
#             }
#         )

#         result = evaluate(
#             dataset,
#             metrics=[
#                 faithfulness,
#                 answer_relevancy,
#                 context_precision,
#             ],
#             llm=self.llm,
#         )

#         return {
#             "faithfulness": float(
#                 result["faithfulness"]
#             ),
#             "answer_relevancy": float(
#                 result["answer_relevancy"]
#             ),
#             "context_precision": float(
#                 result["context_precision"]
#             ),
#         }

from datasets import Dataset
from ragas import evaluate
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
)
from ragas.run_config import RunConfig
from langchain_ollama import ChatOllama
from langchain_core.embeddings import Embeddings
from ollama import Client

from app.core.config import get_settings


class OllamaSyncEmbeddings(Embeddings):
    """
    LangChain embedding adapter that uses the synchronous
    Ollama Python client.

    This avoids OllamaEmbeddings' async client path, which is
    currently failing in the Windows evaluation environment.
    """

    def __init__(
        self,
        host: str,
        model: str,
    ):
        self.client = Client(host=host)
        self.model = model

    def embed_documents(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        response = self.client.embed(
            model=self.model,
            input=texts,
        )

        return response.embeddings

    def embed_query(
        self,
        text: str,
    ) -> list[float]:
        response = self.client.embed(
            model=self.model,
            input=text,
        )

        return response.embeddings[0]


class RAGASEvaluationService:

    def __init__(self):
        settings = get_settings()

        self.llm = LangchainLLMWrapper(
            ChatOllama(
                base_url=settings.ollama_base_url,
                model=settings.ollama_model,
                temperature=0.0,
            )
        )

        self.embeddings = LangchainEmbeddingsWrapper(
            OllamaSyncEmbeddings(
                host=settings.ollama_base_url,
                model="nomic-embed-text",
            )
        )

    def evaluate_answer(
        self,
        question: str,
        answer: str,
        contexts: list[str],
        reference: str,
    ) -> dict:

        dataset = Dataset.from_dict(
            {
                "user_input": [question],
                "response": [answer],
                "retrieved_contexts": [contexts],
                "reference": [reference],
            }
        )

        result = evaluate(
            dataset,
            metrics=[
                faithfulness,
                answer_relevancy,
                context_precision,
            ],
            llm=self.llm,
            embeddings=self.embeddings,
            run_config=RunConfig(
                max_workers=1,
                timeout=300,
                max_retries=2,
            ),
            raise_exceptions=True,
        )

        return {
            "faithfulness": float(result["faithfulness"][0]),
            "answer_relevancy": float(result["answer_relevancy"][0]),
            "context_precision": float(result["context_precision"][0]),
        }

        # return {
        #     "faithfulness": float(
        #         result["faithfulness"]
        #     ),
        #     "answer_relevancy": float(
        #         result["answer_relevancy"]
        #     ),
        #     "context_precision": float(
        #         result["context_precision"]
        #     ),
        # }

