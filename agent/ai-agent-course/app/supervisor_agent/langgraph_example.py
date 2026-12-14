"""
真实 LangGraph Supervisor 参考写法。

说明：
1. 这个文件用于讲课展示。
2. 真正运行需要安装：
   uv add langgraph langgraph-supervisor langchain-openai
3. 需要配置真实模型 API Key。
4. 本课程主流程仍使用教学版 Supervisor，保证下载后可直接运行。
"""


def langgraph_supervisor_example_code() -> str:
    return r'''
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langgraph_supervisor import create_supervisor


model = ChatOpenAI(model="gpt-4.1")


research_agent = create_react_agent(
    model=model,
    tools=[search_web, search_enterprise_kb],
    name="research_agent",
    prompt="你是 Research Agent，只负责资料检索和事实整理，不负责写最终报告。",
)

data_agent = create_react_agent(
    model=model,
    tools=[query_sales_data, calculate_metrics],
    name="data_agent",
    prompt="你是 Data Agent，只负责数据查询、指标计算和异常分析。",
)

writer_agent = create_react_agent(
    model=model,
    tools=[],
    name="writer_agent",
    prompt="你是 Writer Agent，只负责把已有结论写成结构化报告。",
)

workflow = create_supervisor(
    agents=[
        research_agent,
        data_agent,
        writer_agent,
    ],
    model=model,
    prompt=(
        "你是 Supervisor Agent。"
        "你的职责是理解用户目标、选择合适的 Agent、分配任务、"
        "收集结果，并最终输出结构化答案。"
    ),
)

app = workflow.compile()

result = app.invoke({
    "messages": [
        {
            "role": "user",
            "content": "分析最近 3 个月销售下滑原因，并输出经营分析报告。",
        }
    ]
})
'''