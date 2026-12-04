from dotenv import load_dotenv

from langchain.tools import tool

from deepagents import create_deep_agent

from app.knowledge import vector_store

load_dotenv()


retriever = vector_store.as_retriever(
    search_kwargs={
        "k": 4,
    }
)


@tool
def search_enterprise_knowledge(query: str) -> str:
    """
    搜索企业知识库。

    当需要查询企业制度、产品资料、
    业务流程和内部知识时使用。

    参数:
        query: 企业知识检索问题
    """

    documents = retriever.invoke(query)

    if not documents:

        return "知识库没有检索到相关内容。"

    result = []

    for index, doc in enumerate(
        documents,
        start=1,
    ):

        source = doc.metadata.get(
            "source",
            "未知来源",
        )

        page = doc.metadata.get("page")

        result.append(
            f"[{index}] 来源：{source}，页码：{page}\n"
            f"{doc.page_content}"
        )

    return "\n\n".join(result)



agent = create_deep_agent(
    model="openai:deepseek-chat",
    tools=[search_enterprise_knowledge],
    system_prompt="""
你是企业知识分析 Agent。

你可以使用 search_enterprise_knowledge
工具查询企业知识库。

执行要求：

1. 涉及企业内部知识的问题必须检索知识库。
2. 复杂问题可以拆分为多个检索任务。
3. 对多个检索结果进行综合分析。
4. 不允许编造企业制度或业务事实。
5. 重要结论需要注明知识来源。
6. 如果知识库没有相关信息，
   明确告知用户缺少依据。
7. 最终回答应准确、清晰、有条理。
""",
)


def ask_deep_agent(question: str):

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question,
                }
            ]
        }
    )

    return result


result = ask_deep_agent(
    "请结合公司制度分析员工出差报销需要满足哪些条件，"
    "并总结常见的报销问题。"
)

print(result["messages"][-1].content)