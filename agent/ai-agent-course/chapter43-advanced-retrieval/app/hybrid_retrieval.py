from langchain_community.retrievers import BM25Retriever

from langchain_core.documents import Document

from langchain_classic.retrievers import EnsembleRetriever

from app.base_retrieval import vector_retriever


documents = [
    Document(
        page_content="ERP-2026-001 项目审批状态为已通过。",
        metadata={
            "source": "project-approval.txt",
        },
    ),
    Document(
        page_content="ERP-2026-002 项目审批状态为待审核。",
        metadata={
            "source": "project-approval.txt",
        },
    ),
    Document(
        page_content="订单退款需要经过售后审核和财务审批。",
        metadata={
            "source": "refund-policy.txt",
        },
    ),
]


bm25_retriever = BM25Retriever.from_documents(
    documents
)

bm25_retriever.k = 5



hybrid_retriever = EnsembleRetriever(
    retrievers=[
        bm25_retriever,
        vector_retriever,
    ],
    weights=[
        0.4,
        0.6,
    ]
)


docs = hybrid_retriever.invoke(
    "ERP-2026-001 项目的审批状态是什么？"
)

for doc in docs:
    print(doc.page_content)