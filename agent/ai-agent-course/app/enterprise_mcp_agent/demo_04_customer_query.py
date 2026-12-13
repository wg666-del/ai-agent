from app.enterprise_mcp_agent.service import enterprise_mcp_agent_service


def main():
    result = enterprise_mcp_agent_service.run(
        user_request="帮我查一下手机号 13800000000 的客户信息",
        user_id="u_10001",
        role="customer_service",
    )

    print("status:", result["status"])
    print("intent:", result["intent"])
    print("selected_tool:", result["selected_tool"])
    print("=" * 100)
    print("final_answer:")
    print(result["final_answer"])


if __name__ == "__main__":
    main()