from langchain_classic.retrievers import (
    ParentDocumentRetriever,
)

from langchain_core.documents import Document

from langchain_core.stores import InMemoryStore

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
)

from app.knowledge import vector_store


# 小 Chunk：用于精确向量检索
child_splitter = RecursiveCharacterTextSplitter(
    chunk_size=400,
    chunk_overlap=80,
)

# Parent Chunk：用于保留完整上下文
parent_splitter = RecursiveCharacterTextSplitter(
    chunk_size=2000,
    chunk_overlap=200,
)

docstore = InMemoryStore()

parent_retriever = ParentDocumentRetriever(
    vectorstore=vector_store,
    docstore=docstore,
    child_splitter=child_splitter,
    parent_splitter=parent_retriever,
)


def add_parent_documents(
    documents: list[Document],
):
    parent_retriever.add_documents(
        documents,
    )


def retrieve_parent_documents(
    query: str,
):
    return parent_retriever.invoke(
        query
    )


docs = retrieve_parent_documents(
    "员工出差报销需要什么条件？"
)

for doc in docs:
    print(doc.page_content)