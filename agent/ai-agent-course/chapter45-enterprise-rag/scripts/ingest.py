import sys
from pathlib import Path

# 将项目根目录加入 sys.path，保证无论从哪个目录运行都能导入 app 包
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.knowledge import ingest_documents


if __name__ == "__main__":

    result = ingest_documents()

    print("\n========== 知识入库完成 ==========")

    print(f"原始文档数量：{result['document_count']}")

    print(f"切分片段数量：{result['chunk_count']}")

    print(f"成功入库数量：{result['inserted_count']}")