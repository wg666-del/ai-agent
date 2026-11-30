import os

from typing import TypedDict

from dotenv import load_dotenv

from pydantic import BaseModel, Field

from langchain_openai import ChatOpenAI

from langchain_core.prompts import ChatPromptTemplate

from langgraph.graph import (
    START,
    END,
    StateGraph,
)

from app.base_retrieval import vector_retriever


load_dotenv()


llm = ChatOpenAI(
    model="deepseek-chat",
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url="https://api.deepseek.com",
    temperature=0,
)


class RetrievalState(TypedDict):
    question: str
    query: str
    documents: list
    answer: str
    retry_count: int

rewrite_prompt = ChatPromptTemplate.from_template(
    """
你是一名企业知识库检索专家。

请将问题改写为更适合检索的表达。

要求：
1. 保留核心业务意图。
2. 补充必要关键词。
3. 不要回答问题。
4. 只输出检索查询。

原始问题：
{question}
"""
)


def rewrite_node(state: RetrievalState):
    result = (rewrite_prompt | llm).invoke({
        "question": state["question"],
    })

    return {
        "query": result.content,
    }

def retrieve_node(state: RetrievalState):
    docs = vector_retriever.invoke(
        state["query"],
    )

    return {
        "documents": docs,
    }


class DocumentGrade(BaseModel):
    relevant: bool = Field(
        description="检索内容是否与问题相关",
    )

    reason: str = Field(
        description="判断理由",
    )


grade_llm = llm.with_structured_output(
    DocumentGrade
)

def grade_node(state: RetrievalState):
    documents = state["documents"]

    if not documents:
        return {
            "relevant": False,
        }

    context = "\n\n".join(
        doc.page_content
        for doc in documents
    )

    result = grade_llm.invoke(
        [
            {
                "role": "system",
                "content": """
判断检索内容是否包含回答问题所需的核心知识。

如果检索内容与问题无关，返回 relevant=false。
如果检索内容足以支持回答，返回 relevant=true。
""",
            },
                        {
                "role": "user",
                "content": f"""
问题：
{state["question"]}

检索内容：
{context}
""",
            },
        ]
    )

    return {
        "relevant": result.relevant,
        "grade_reason": result.reason,
        "retry_count": state.get(
            "retry_count",
            0,
        ),
    }


def generate_node(state: RetrievalState):
    context = "\n\n".join(
        doc.page_content
        for doc in state["documents"]
    )

    response = llm.invoke(
        [
            {
                "role": "system",
                "content": """
你是企业知识库助手。

必须根据检索内容回答问题。

如果检索内容不足，请明确说明。
不得编造企业业务规则。
""",
            },
            {
                "role": "user",
                "content": f"""
问题：
{state["question"]}

知识内容：
{context}
""",
            },
        ]
    )

    return {
        "answer": response.content,
    }


def route_after_grade(state: RetrievalState):
    retry_count = state.get(
        "retry_count",
        0,
    )

    relevant = state.get(
        "relevant",
        False,
    )

    if relevant:
        return "generate"

    if retry_count >= 2:
        return "generate"

    return "rewrite"


def retry_node(state: RetrievalState):
    return {
        "retry_count": state.get(
            "retry_count",
            0,
        ) + 1,
    }



builder = StateGraph(
    RetrievalState
)

builder.add_node(
    "rewrite",
    rewrite_node,
)

builder.add_node(
    "retrieve",
    retrieve_node,
)

builder.add_node(
    "grade",
    grade_node,
)

builder.add_node(
    "generate",
    generate_node,
)

builder.add_node(
    "retry",
    retry_node,
)

builder.add_edge(
    START,
    "rewrite",
)

builder.add_edge(
    "rewrite",
    "retrieve",
)

builder.add_edge(
    "retrieve",
    "grade",
)

builder.add_conditional_edges(
    "grade",
    route_after_grade,
    {
        "generate": "generate",
        "rewrite": "retry",
    },
)

builder.add_edge(
    "retry",
    "rewrite",
)

builder.add_edge(
    "generate",
    END,
)

agentic_retrieval_graph = builder.compile()


result = agentic_retrieval_graph.invoke(
    {
        "question": "结合产品手册分析产品故障原因",
        "query": "",
        "documents": [],
        "answer": "",
        "retry_count": 0,
    }
)

print(result["answer"])