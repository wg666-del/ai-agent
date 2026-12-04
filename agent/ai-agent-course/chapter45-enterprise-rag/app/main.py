from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.rag_graph import ask_rag

app = FastAPI(
    title="Enterprise RAG API",
    description="企业 AI 知识库",
    version="1.0.0"
)


class RAGRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000,
    )


class SourceItem(BaseModel):

    index: int

    file_name: str

    source: str

    page: int | None = None


class RAGResponse(BaseModel):

    question: str

    answer: str

    sources: list[SourceItem]


@app.post(
    "/api/v1/rag/ask",
    response_model=RAGResponse,
)
def rag_ask(request: RAGRequest):

    result = ask_rag(request.question)

    return result