"""
LangGraph Multi-Agent 协作模式参考代码。

说明：
1. 这个文件用于课程展示。
2. 真正运行需要安装 langgraph、langgraph-supervisor、langgraph-swarm、langchain-openai。
3. 教学版代码不依赖真实 LLM，保证下载后可直接运行。
"""


def supervisor_example() -> str:
    return r'''
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langgraph_supervisor import create_supervisor

model = ChatOpenAI(model="gpt-4.1")

research_agent = create_react_agent(
    model=model,
    tools=[search_web],
    name="research_agent",
    prompt="你是 Research Agent，只负责资料整理。",
)

writer_agent = create_react_agent(
    model=model,
    tools=[],
    name="writer_agent",
    prompt="你是 Writer Agent，只负责写报告。",
)

workflow = create_supervisor(
    agents=[research_agent, writer_agent],
    model=model,
    prompt="你是 Supervisor，负责调度 Worker 并输出最终答案。",
)

app = workflow.compile()
'''


def handoff_example() -> str:
    return r'''
from langgraph.types import Command

def customer_agent(state) -> Command:
    if "退款" in state["messages"][-1].content:
        return Command(
            update={"active_agent": "refund_agent"},
            goto="refund_agent",
        )

    return Command(
        update={"answer": "客服 Agent 已处理。"},
        goto="__end__",
    )
'''


def swarm_example() -> str:
    return r'''
from langgraph_swarm import create_swarm, create_handoff_tool

# Swarm 中每个 Agent 可以根据专长 handoff 给其他 Agent。
# 适合多领域动态对话，但企业落地要特别注意权限、Trace 和循环控制。
'''