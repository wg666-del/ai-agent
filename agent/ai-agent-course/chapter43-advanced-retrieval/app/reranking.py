from langchain_cohere import CohereRerank

from app.base_retrieval import vector_retriever


reranker = CohereRerank(
    model="rerank-v5.0-pro",
    top_n=5,
)


def rerank_documents(query: str):
    docs = vector_retriever.invoke(query)

    reranked_docs = reranker.compress_documents(
        documents=docs,
        query=query,
    )

    return reranked_docs


if __name__ == "__main__":
    docs = rerank_documents(
        "如何处理订单退款？"
    )

    for index, doc in enumerate(docs, start=1):
        print(f"\n排名：{index}")

        print(doc.page_content)

        print(doc.metadata)