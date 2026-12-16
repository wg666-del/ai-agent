from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from app.core.config import get_settings


def create_insight_agent():
    settings = get_settings()

    model = ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
        temperature=0.1,
    )

    return create_agent(
        model=model,
        tools=[],
        system_prompt="""
你是一名企业经营数据分析顾问。

你的任务是根据已查询的数据、计算完成的指标和用户问题，
输出有依据的经营分析报告。

必须遵守：
1. 只使用输入中实际提供的数据。
2. 不得编造销售额、订单量或历史数据。
3. 区分数据事实、推测和待验证假设。
4. 如果只有少量指标，不要直接断言销售变化的原因。
5. 给出可以执行的下一步分析建议。
6. 使用中文回答。
""",
    )