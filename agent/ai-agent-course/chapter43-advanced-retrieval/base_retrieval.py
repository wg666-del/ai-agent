from app.knowledge import vector_store


vector_retriever = vector_store.as_retriever(
    search_kwargs={
        "k": 10,
    }
)



def retrieve_documents(query: str):
    return vector_retriever.invoke(query)


if __name__ == "__main__":
    docs = retrieve_documents(
        "订单退款需要什么条件？"
    )

    for index, doc in enumerate(docs, start=1):
        print(f"\n文档 {index}")

        print(doc.page_content)

        print(doc.metadata)