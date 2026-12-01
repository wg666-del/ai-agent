from app.rag_graph import rag_graph


def rag_target(inputs: dict) -> dict:
    question = inputs["question"]

    result = rag_graph.invoke(
        {
            "question": question,
        }
    )

    context = result.get("context", [])

    context_text = "\n\n".join(
        doc.page_content
        for doc in context
    )

    sources = [
        {
            "source": doc.metadata.get(
                "source",
                "unknown",
            ),
            "page": doc.metadata.get("page"),
        }
        for doc in context
    ]

    return {
        "answer": result["answer"],
        "context": context_text,
        "sources": sources,
    }