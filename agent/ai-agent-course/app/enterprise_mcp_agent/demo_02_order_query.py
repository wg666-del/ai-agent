from app.enterprise_mcp_agent.service import enterprise_mcp_agent_service


def main():
    result = enterprise_mcp_agent_service.run(
        user_request="帮我查一下订单 10001 到哪了",
        user_id="u_10001",
        role="customer_service",
    )

    print("status:", result["status"])
    print("intent:", result["intent"])
    print("selected_tool:", result["selected_tool"])
    print("=" * 100)
    print("final_answer:")
    print(result["final_answer"])
    print("=" * 100)
    print("traces:")
    for trace in result["traces"]:
        print(trace["event"], trace["message"])


if __name__ == "__main__":
    main()