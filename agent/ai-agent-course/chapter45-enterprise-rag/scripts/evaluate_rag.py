from langsmith import Client

client = Client()

dataset_name = "chapter45-enterprise-rag-evaluation"

if not client.has_dataset(
    dataset_name=dataset_name,
):

    dataset = client.create_dataset(
        dataset_name=dataset_name,
        description="企业知识库 RAG 评测数据集",
    )

    client.create_examples(
        inputs=[
            {
                "question": "公司员工出差报销需要满足哪些条件？"
            },
            {
                "question": "公司产品的售后服务流程是什么？"
            },
            {
                "question": "员工请假需要经过哪些审批？"
            },
        ],
        outputs=[
            {
                "answer": "员工出差需要提前申请，并提交相关报销凭证。"
            },
            {
                "answer": "售后服务需要按照公司规定的流程提交申请并处理。"
            },
            {
                "answer": "员工请假需要按照公司制度提交申请并完成审批。"
            },
        ],
        dataset_id=dataset.id,
    )

print("LangSmith Dataset 创建完成")


from langsmith import evaluate

from app.rag_graph import ask_rag


def rag_target(inputs: dict) -> dict:

    result = ask_rag(
        inputs["question"]
    )

    return {
        "answer": result["answer"],
        "sources": result["sources"],
    }


def answer_contains_reference(
    run,
    example,
):

    prediction = (
        run.outputs.get("answer", "")
        if run.outputs
        else ""
    )

    reference = (
        example.outputs.get("answer", "")
        if example.outputs
        else ""
    )

    score = (
        reference in prediction
        if reference
        else False
    )

    return {
        "key": "reference_contains",
        "score": int(score),
    }


if __name__ == "__main__":

    results = evaluate(
        rag_target,
        data=dataset_name,
        evaluators=[
            answer_contains_reference,
        ],
        experiment_prefix="chapter45-rag",
    )

    print(results)