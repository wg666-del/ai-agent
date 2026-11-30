from langchain_classic.retrievers import ContextualCompressionRetriever

from langchain_cohere import CohereRerank

from app.base_retrieval import vector_retriever

compressor = CohereRerank(
    model="rerank-v5.0-pro",
    top_n=4,
)


compression_retriever = ContextualCompressionRetriever(
    base_compressor=compressor,
    base_retriever=vector_retriever,
)


def retrieve_compressed_context(
    query: str,
):
    return compression_retriever.invoke(
        query,
    )

if __name__ == "__main__":
    docs = retrieve_compressed_context(
        "员工出差报销需要什么条件？"
    )

    for doc in docs:
        print(doc.page_content)