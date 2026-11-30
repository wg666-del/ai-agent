from langchain_classic.retrievers import MultiQueryRetriever

from app.base_retrieval import vector_retriever
from app.multi_query import llm


multi_query_retriever = MultiQueryRetriever.from_llm(
    retriever=vector_retriever,
    llm=llm,
    include_original=True,
)

docs = multi_query_retriever.invoke(
    "如何处理订单退款？"
)