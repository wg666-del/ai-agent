from app.enterprise_mcp_agent.service import enterprise_mcp_agent_service


def run_case(user_request: str, role: str, user_id: str):
    result = enterprise_mcp_agent_service.run(
        user_request=user_request,
        user_id=user_id,
        role=role,
    )

    if result["status"] == "waiting_approval":
        approval_id = result["approval"]["approval_id"]
        enterprise_mcp_agent_service.approve(approval_id)

        result = enterprise_mcp_agent_service.run(
            user_request=user_request,
            user_id=user_id,
            role=role,
            confirmed_approval_id=approval_id,
        )

    print("user_request:", user_request)
    print("role:", role)
    print("status:", result["status"])
    print("intent:", result["intent"])
    print("final_answer:")
    print(result["final_answer"])
    print("traces:")
    for trace in result["traces"]:
        print("-", trace["event"], trace["message"])
    print("=" * 120)


def main():
    cases = [
        {
            "user_request": "帮我查一下订单 10001 到哪了",
            "role": "customer_service",
            "user_id": "u_10001",
        },
        {
            "user_request": "订单未发货可以退款吗？",
            "role": "customer_service",
            "user_id": "u_10001",
        },
        {
            "user_request": "帮我查一下手机号 13800000000 的客户信息",
            "role": "customer_service",
            "user_id": "u_10001",
        },
        {
            "user_request": "帮订单 10003 发起退款",
            "role": "admin",
            "user_id": "admin_001",
        },
    ]

    for case in cases:
        run_case(**case)

    print("Gateway traces:")
    for trace in enterprise_mcp_agent_service.list_traces():
        print(trace["event"], trace["message"])


if __name__ == "__main__":
    main()