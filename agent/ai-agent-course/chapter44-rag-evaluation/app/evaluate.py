import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# 直接运行 python app/evaluate.py 时，Python 只会把脚本所在的 app/ 目录
# 放进 sys.path，项目根目录不在其中，导致 import app.xxx 失败。
# 这里显式把项目根目录加入 sys.path，保证 app 包可以被正常导入。
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

load_dotenv()

from langsmith import evaluate

from app.target import rag_target

from app.evaluators import (
    answer_correctness,
    faithfulness,
    answer_relevance,
    context_precision,
)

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