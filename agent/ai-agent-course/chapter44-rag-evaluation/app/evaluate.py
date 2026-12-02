import os

from dotenv import load_dotenv
from langsmith import evaluate

from app.target import rag_target

from app.evaluators import (
    answer_correctness,
    faithfulness,
    answer_relevance,
    context_precision,
)

load_dotenv()

DATASET_NAME = os.getenv(
    "DATASET_NAME",
    "enterprise-rag-evaluation",
)


def run_evaluation():
    results = evaluate(
        rag_target,
        data=DATASET_NAME,
        evaluators=[
            answer_correctness,
            faithfulness,
            answer_relevance,
            context_precision,
        ],
        experiment_prefix="enterprise-rag-v1",
        description="企业知识库 RAG 全量评估",
        max_concurrency=2,
    )

    print("RAG Evaluation 执行完成")

    print(results)


if __name__ == "__main__":
    run_evaluation()