import asyncio
import json
import os

from pathlib import Path
from uuid import UUID

from app.features.llm.dependencies import get_rag_service
from app.features.evaluation.service import RAGASEvaluationService
from app.features.chat.schemas import ChatRequest


DATASET_PATH = Path(__file__).parent / "dataset.json"


async def run():

    with open(
        DATASET_PATH,
        "r",
        encoding="utf-8",
    ) as file:
        dataset = json.load(file)

    rag_service = get_rag_service()
    evaluator = RAGASEvaluationService()

    # owner_id = UUID("00000000-0000-0000-0000-000000000001")
    owner_id = UUID(os.environ["EVALUATION_OWNER_ID"])

    results = []

    for item in dataset:

        result = await rag_service.answer(
            request=ChatRequest(
                query=item["question"],
            ),
            owner_id=owner_id,
            history=[],
            conversation_history=[],
        )

        contexts = [
            source.content
            for source in result.sources
        ]

        scores = evaluator.evaluate_answer(
            question=item["question"],
            answer=result.answer,
            contexts=contexts,
            reference=item["ground_truth"],
        )

        results.append(
            {
                "question": item["question"],
                "scores": scores,
            }
        )

    print(
        json.dumps(
            results,
            indent=2,
        )
    )


if __name__ == "__main__":
    asyncio.run(run())




# import asyncio
# import json
# from uuid import UUID

# from pathlib import Path

# from app.features.llm.dependencies import (
#     get_rag_service,
# )

# from app.features.evaluation.service import (
#     RAGASEvaluationService,
# )
# from app.features.chat.schemas import ChatRequest


# DATASET_PATH = Path(__file__).parent / "dataset.json"


# async def run():

#     with open(
#         DATASET_PATH,
#         "r",
#         encoding="utf-8",
#     ) as file:
#         dataset = json.load(file)

#     rag_service = get_rag_service()
#     evaluator = RAGASEvaluationService()

#     owner_id = UUID("00000000-0000-0000-0000-000000000001")

#     results = []


#     for item in dataset:

#         # result = await rag_service.answer(
#         #     question=item["question"],
#         #     conversation_history=[],
#         # )

#         result = await rag_service.answer(
#             request=ChatRequest(
#                 query=item["question"],
#             ),
#             owner_id=owner_id,
#             history=[],
#             conversation_history=[],
#         )

#         contexts = [
#             source.content
#             for source in result.sources
#         ]

#         scores = evaluator.evaluate_answer(
#             question=item["question"],
#             answer=result.answer,
#             contexts=contexts,
#         )

#         results.append(
#             {
#                 "question": item["question"],
#                 "scores": scores,
#             }
#         )

#     print(
#         json.dumps(
#             results,
#             indent=2,
#         )
#     )


# if __name__ == "__main__":
#     asyncio.run(run())