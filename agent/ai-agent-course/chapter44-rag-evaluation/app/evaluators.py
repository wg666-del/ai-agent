import os

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_openai import ChatOpenAI

load_dotenv()


class JudgeResult(BaseModel):
    score: float = Field(
        ge=0,
        le=1,
        description="评估得分，范围为 0-1",
    )
    explanation: str = Field(
        description="评分理由",
    )



judge_llm = ChatOpenAI(
    model=os.environ.get("JUDGE_MODEL", "deepseek-chat"),
    api_key=os.environ.get("DEEPSEEK_API_KEY")
    or os.environ.get("OPENAI_API_KEY"),
    base_url=os.environ.get(
        "DEEPSEEK_BASE_URL",
        "https://api.deepseek.com",
    ),
    temperature=0,
).with_structured_output(JudgeResult)


CORRECTNESS_PROMPT = """
你是一名企业知识库质量评估专家。

请根据参考答案评估 AI 回答的正确性。

评分标准：

1. 事实准确性。
2. 是否遗漏关键业务条件。
3. 是否存在与参考答案冲突的信息。
4. 是否添加未经证实的业务规则。
5. 是否真正回答了问题。

评分范围：

0.0：完全错误或答非所问。
0.3：存在明显错误或严重遗漏。
0.5：部分正确，但遗漏重要信息。
0.8：基本正确，只有轻微遗漏。
1.0：准确完整，符合参考答案。

不要因为回答语言流畅就提高评分。
只关注事实和业务正确性。
"""


def answer_correctness(
    inputs: dict,
    outputs: dict,
    reference_outputs: dict,
):
    question = inputs["question"]

    reference_answer = reference_outputs["answer"]

    prediction = outputs["answer"]

    messages = [
        {
            "role": "system",
            "content": CORRECTNESS_PROMPT,
        },
        {
            "role": "user",
            "content": f"""
问题：
{question}

参考答案：
{reference_answer}

模型回答：
{prediction}
""",
        },
    ]

    result = judge_llm.invoke(messages)

    return {
        "key": "answer_correctness",
        "score": result.score,
        "comment": result.explanation,
    }




FAITHFULNESS_PROMPT = """
你是一名企业 AI 知识库幻觉评估专家。

请判断模型回答中的事实是否能够被检索上下文支持。

评估要求：

1. 逐项检查回答中的事实性陈述。
2. 判断这些陈述是否能从上下文中得到支持。
3. 如果出现上下文没有提及的业务规则，应该扣分。
4. 如果回答与上下文冲突，应该严重扣分。
5. 不要将常识推测当作上下文证据。
6. 对于明确标记为推测的内容，可以根据其表达方式判断。

评分：

1.0：所有事实均有上下文支持。
0.8：大部分事实有依据，存在少量轻微不确定内容。
0.5：存在较多无法被上下文支持的内容。
0.0：回答严重脱离上下文或存在明显幻觉。
"""


def faithfulness(
    inputs: dict,
    outputs: dict,
):
    question = inputs["question"]

    context = outputs.get(
        "context",
        "",
    )

    answer = outputs["answer"]

    messages = [
        {
            "role": "system",
            "content": FAITHFULNESS_PROMPT,
        },
        {
            "role": "user",
            "content": f"""
问题：
{question}

检索上下文：
{context}

模型回答：
{answer}
""",
        },
    ]

    result = judge_llm.invoke(messages)

    return {
        "key": "faithfulness",
        "score": result.score,
        "comment": result.explanation,
    }




RELEVANCE_PROMPT = """
你是一名企业 AI 助手回答质量评估专家。

请评估模型回答与用户问题之间的相关性。

评分标准：

1. 是否直接回答用户问题。
2. 是否覆盖用户关注的核心内容。
3. 是否存在大量无关信息。
4. 是否遗漏问题的主要诉求。
5. 是否存在答非所问。

评分范围：

1.0：回答完全相关，直接解决问题。
0.8：回答基本相关，少量内容不必要。
0.5：只回答了部分问题。
0.2：大部分内容与问题无关。
0.0：完全答非所问。
"""


def answer_relevance(
    inputs: dict,
    outputs: dict,
):
    messages = [
        {
            "role": "system",
            "content": RELEVANCE_PROMPT,
        },
        {
            "role": "user",
            "content": f"""
用户问题：
{inputs["question"]}

模型回答：
{outputs["answer"]}
""",
        },
    ]

    result = judge_llm.invoke(messages)

    return {
        "key": "answer_relevance",
        "score": result.score,
        "comment": result.explanation,
    }




CONTEXT_PRECISION_PROMPT = """
你是一名企业知识检索评估专家。

请判断检索到的上下文与用户问题之间的相关性。

评估标准：

1. 文档是否包含回答问题所需的知识。
2. 文档是否提供与问题相关的事实。
3. 是否包含明显无关内容。
4. 是否包含重复或者无价值的信息。
5. 检索内容是否能够帮助回答问题。

评分范围：

1.0：检索内容高度相关，基本没有噪声。
0.8：大部分内容相关，存在少量无关内容。
0.5：相关与无关内容混杂。
0.2：大部分检索内容与问题无关。
0.0：完全没有检索到相关知识。
"""


def context_precision(
    inputs: dict,
    outputs: dict,
):
    question = inputs["question"]

    context = outputs.get(
        "context",
        "",
    )

    messages = [
        {
            "role": "system",
            "content": CONTEXT_PRECISION_PROMPT,
        },
        {
            "role": "user",
            "content": f"""
用户问题：
{question}

检索上下文：
{context}
""",
        },
    ]

    result = judge_llm.invoke(messages)

    return {
        "key": "context_precision",
        "score": result.score,
        "comment": result.explanation,
    }