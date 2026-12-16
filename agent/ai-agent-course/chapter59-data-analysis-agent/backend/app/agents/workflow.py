from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.insight_agent import create_insight_agent
from app.services.metrics_service import (
build_sales_chart,
calculate_metrics,
)


class AnalysisState(TypedDict, total=False):
    question: str
    rows: list[dict]
    metrics: list[dict]
    chart: dict
    report: str
    workflow: list[str]


def prepare_data(state: AnalysisState) -> dict:
    rows = state["rows"]

    return {
        "metrics": calculate_metrics(rows),
        "chart": build_sales_chart(rows),
        "workflow": ["数据准备完成"],
    }


def generate_insight(state: AnalysisState) -> dict:
    agent = create_insight_agent()

    prompt = f"""
用户问题：
{state["question"]}

授权范围内的数据：
{state["rows"]}

计算后的指标：
{state["metrics"]}

请根据实际数据生成经营分析报告，包含：
1. 数据范围
2. 核心指标
3. 主要趋势
4. 待验证的业务假设
5. 后续建议

不要编造数据，也不要把相关性直接说成因果关系。
"""

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ]
        }
    )

    return {
        "report": str(result["messages"][-1].content),
        "workflow": [
            "数据准备完成",
            "指标计算完成",
            "AI 分析报告生成完成",
        ],
    }


def build_analysis_graph():
    builder = StateGraph(AnalysisState)

    builder.add_node("prepare_data", prepare_data)
    builder.add_node("generate_insight", generate_insight)

    builder.add_edge(START, "prepare_data")
    builder.add_edge("prepare_data", "generate_insight")
    builder.add_edge("generate_insight", END)

    return builder.compile()


analysis_graph = build_analysis_graph()