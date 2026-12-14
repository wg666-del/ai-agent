from app.supervisor_agent.service import supervisor_agent_service


def main():
    plan = supervisor_agent_service.create_plan(
        "帮我分析最近 3 个月销售数据，找出收入下降原因，并输出经营分析报告。"
    )

    print(plan)


if __name__ == "__main__":
    main()