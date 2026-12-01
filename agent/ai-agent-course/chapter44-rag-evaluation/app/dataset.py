import json
import os
from pathlib import Path

from dotenv import load_dotenv
from langsmith import Client

load_dotenv()

client = Client()

DATASET_NAME = os.getenv(
  "DATASET_NAME",
  "enterprise-rag-evaluation"
)

BASE_DIR = Path(__file__).resolve().parents[1]
TEST_CASES_PATH = BASE_DIR / "datasets" / "rag_test_cases.json"


def load_test_cases() -> list[dict]:
    with open(
        TEST_CASES_PATH,
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def get_or_create_dataset():
    # LangSmith 的 dataset 名称唯一，重复创建会返回 409 Conflict。
    # 因此先查询是否已存在：存在则复用，不存在才创建。
    if client.has_dataset(dataset_name=DATASET_NAME):
        dataset = client.read_dataset(
            dataset_name=DATASET_NAME
        )

        print("Dataset 已存在，直接复用")
        return dataset

    dataset = client.create_dataset(
        dataset_name=DATASET_NAME,
        description="企业知识库 RAG 评估数据集",
    )

    print("Dataset 创建完成")
    return dataset


def create_dataset():
    dataset = get_or_create_dataset()

    existing_questions = {
        example.inputs.get("question")
        for example in client.list_examples(
            dataset_id=dataset.id
        )
    }

    # 只补充尚未写入的用例，保证脚本可以重复执行而不会产生重复数据。
    inputs = []
    outputs = []

    for item in load_test_cases():
        if item["question"] in existing_questions:
            continue

        inputs.append(
            {
                "question": item["question"],
                "expected_context": item.get(
                    "expected_context",
                    [],
                ),
            }
        )

        outputs.append(
            {
                "answer": item["reference_answer"],
            }
        )

    if inputs:
        client.create_examples(
            inputs=inputs,
            outputs=outputs,
            dataset_id=dataset.id,
        )

        print(f"新增 {len(inputs)} 条测试用例")
    else:
        print("测试用例已存在，无需重复写入")

    print("Dataset ID:", dataset.id)
    print("Dataset Name:", DATASET_NAME)


if __name__ == "__main__":
    create_dataset()