import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from langchain_ollama import OllamaEmbeddings
from langchain_postgres import PGEngine, PGVectorStore

from langchain_community.document_loaders import (
    DirectoryLoader,
    PyPDFLoader,
    TextLoader,
)

from langchain_text_splitters import RecursiveCharacterTextSplitter


# Windows 默认的 ProactorEventLoop 不被 psycopg 异步模式支持，
# 必须在 PGEngine 创建事件循环之前切换成 SelectorEventLoop。
if sys.platform == "win32":
    asyncio.set_event_loop_policy(
        asyncio.WindowsSelectorEventLoopPolicy()
    )


load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[1]

# 使用项目相对路径，避免从其它目录运行时找不到 data/knowledge。
DATA_DIR = BASE_DIR / "data" / "knowledge"

TABLE_NAME = "enterprise_knowledge"

# nomic-embed-text 的向量维度是 768（不是 728）。
VECTOR_SIZE = 768

POSTGRES_URL = os.environ["POSTGRES_URL"]


# LangChain 官方 Ollama Embeddings
embeddings = OllamaEmbeddings(
    model=os.getenv(
        "OLLAMA_EMBEDDING_MODEL",
        "nomic-embed-text",
    ),
    base_url=os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434",
    ),
)


# LangChain PostgreSQL Vector Store
engine = PGEngine.from_connection_string(
    url=POSTGRES_URL,
)


def initialize_vector_store():

    try:
        engine.init_vectorstore_table(
            table_name=TABLE_NAME,
            vector_size=VECTOR_SIZE,
        )
    except Exception as exc:
        # 表已存在时不再重复创建，保证脚本可以重复执行。
        if "already exists" not in str(exc).lower():
            raise

    return PGVectorStore.create_sync(
        engine=engine,
        table_name=TABLE_NAME,
        embedding_service=embeddings,
    )


vector_store = initialize_vector_store()


def load_documents():

    pdf_loader = DirectoryLoader(
        str(DATA_DIR),
        glob="**/*.pdf",
        loader_cls=PyPDFLoader,
        show_progress=True,
    )

    txt_loader = DirectoryLoader(
        str(DATA_DIR),
        glob="**/*.txt",
        loader_cls=TextLoader,
        loader_kwargs={
            "encoding": "utf-8",
        },
        show_progress=True,
    )

    pdf_docs = pdf_loader.load()

    txt_docs = txt_loader.load()

    return pdf_docs + txt_docs


def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
    )

    return splitter.split_documents(documents)

def ingest_documents():

    documents = load_documents()

    if not documents:
        raise ValueError("没有发现需要入库的文档")

    chunks = split_documents(documents)

    ids = vector_store.add_documents(
        documents=chunks,
    )

    return {
        "document_count": len(documents),
        "chunk_count": len(chunks),
        "inserted_count": len(ids),
    }



retriever = vector_store.as_retriever(
    search_kwargs={
        "k": 4,
    }
)


# 这段检索测试只在直接运行 python app/knowledge.py 时执行，
# 避免 import app.knowledge 时（如 uvicorn 启动）就发起一次检索。
if __name__ == "__main__":

    docs = retriever.invoke(
        "公司员工出差报销需要满足哪些条件？"
    )

    for doc in docs:

        print(doc.page_content)

        print(doc.metadata)