"""
企业知识库 RAG Graph。

说明：

1. 本项目是独立的教学项目，没有引入向量数据库，
   这里使用内存知识库 + 字符 n-gram 相似度完成检索。
2. 生成节点调用 DeepSeek 模型，只能依据检索到的上下文回答。
3. 对 target.py 暴露编译好的 rag_graph，调用方式为：

   result = rag_graph.invoke({"question": "..."})

   返回结果包含 question、context、answer 三个字段。
"""

from __future__ import annotations

import os
from typing import TypedDict

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

load_dotenv()


# 演示用的企业知识库，内容与 datasets/rag_test_cases.json 对应。
KNOWLEDGE_BASE = [
    Document(
        page_content=(
            "员工出差申请需要经过直属负责人审批。"
            "报销费用必须符合公司差旅标准。"
            "报销需要提交合法有效的费用凭证。"
            "公司差旅报销仅适用于符合规定的公务出差费用，"
            "私人旅游费用不属于公司差旅报销范围。"
        ),
        metadata={
            "source": "docs/travel_policy.md",
            "page": 1,
        },
    ),
    Document(
        page_content=(
            "根据售后规范，用户申请售后需要提供产品信息、"
            "故障描述以及必要的购买凭证。"
        ),
        metadata={
            "source": "docs/after_sales.md",
            "page": 1,
        },
    ),
    Document(
        page_content=(
            "企业发票需要填写公司名称和纳税人识别号，"
            "个人发票只需要填写个人姓名。"
        ),
        metadata={
            "source": "docs/invoice_policy.md",
            "page": 1,
        },
    ),
    Document(
        page_content=(
            "员工入职满一年后，可以按照公司制度申请年假。"
            "年假申请需要提前在系统中提交，并经直属负责人审批。"
        ),
        metadata={
            "source": "docs/employee_handbook.md",
            "page": 1,
        },
    ),
]

SIMILARITY_TOP_K = 3

FALLBACK_ANSWER = "根据当前资料无法确认。"


class RAGState(TypedDict, total=False):
    question: str
    context: list[Document]
    answer: str


def _char_bigrams(text: str) -> set[str]:
    """把文本切成字符二元组，用于中文场景的轻量相似度计算。"""

    cleaned = "".join(
        char
        for char in text
        if not char.isspace()
    )

    if len(cleaned) < 2:
        return {cleaned} if cleaned else set()

    return {
        cleaned[index:index + 2]
        for index in range(len(cleaned) - 1)
    }


def retrieve(state: RAGState) -> dict:
    question = state["question"]

    question_bigrams = _char_bigrams(question)

    scored = [
        (
            len(question_bigrams & _char_bigrams(document.page_content)),
            document,
        )
        for document in KNOWLEDGE_BASE
    ]

    scored = [
        item
        for item in scored
        if item[0] > 0
    ]

    scored.sort(
        key=lambda item: item[0],
        reverse=True,
    )

    context = [
        document
        for _, document in scored[:SIMILARITY_TOP_K]
    ]

    return {"context": context}


def _get_llm() -> ChatOpenAI:
    api_key = os.getenv("DEEPSEEK_API_KEY")

    if not api_key:
        raise RuntimeError(
            "未配置 DEEPSEEK_API_KEY，"
            "请先把 .env.example 复制为 .env 并填写密钥"
        )

    return ChatOpenAI(
        model=os.getenv("RAG_MODEL", "deepseek-chat"),
        api_key=api_key,
        base_url=os.getenv(
            "DEEPSEEK_BASE_URL",
            "https://api.deepseek.com",
        ),
        temperature=0,
    )


ANSWER_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "你是一名企业知识库问答助手。"
            "只能依据【检索上下文】中的信息回答问题，"
            "不得补充上下文之外的业务规则，也不得编造事实。"
            "如果上下文不足以回答问题，"
            f"请直接回答：{FALLBACK_ANSWER}",
        ),
        (
            "human",
            "【检索上下文】\n{context}\n\n【用户问题】\n{question}",
        ),
    ]
)


def _content_to_text(content) -> str:
    """兼容 AIMessage.content 既可能是字符串、也可能是内容块列表的情况。"""

    if isinstance(content, str):
        return content

    parts: list[str] = []

    for block in content:
        if isinstance(block, str):
            parts.append(block)
        elif isinstance(block, dict):
            parts.append(block.get("text", ""))

    return "".join(parts)


def generate(state: RAGState) -> dict:
    question = state["question"]
    context = state.get("context", [])

    if not context:
        return {"answer": FALLBACK_ANSWER}

    context_text = "\n\n".join(
        f"[{index}] {document.page_content}"
        for index, document in enumerate(context, start=1)
    )

    messages = ANSWER_PROMPT.format_messages(
        context=context_text,
        question=question,
    )

    response = _get_llm().invoke(messages)

    answer = _content_to_text(response.content).strip()

    return {"answer": answer or FALLBACK_ANSWER}


def build_rag_graph():
    graph = StateGraph(RAGState)

    graph.add_node("retrieve", retrieve)
    graph.add_node("generate", generate)

    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "generate")
    graph.add_edge("generate", END)

    return graph.compile()


rag_graph = build_rag_graph()
