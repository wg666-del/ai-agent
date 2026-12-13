from app.enterprise_mcp_agent.service import enterprise_mcp_agent_service


def main():
    user_request = "帮订单 10003 发起退款"

    first = enterprise_mcp_agent_service.run(
        user_request=user_request,
        user_id="admin_001",
        role="admin",
    )

    print("第一次调用：")
    print("status:", first["status"])
    print("approval:", first["approval"])
    print("final_answer:", first["final_answer"])

    approval_id = first["approval"]["approval_id"]

    print("=" * 100)
    print("审批通过：")
    approved = enterprise_mcp_agent_service.approve(
        approval_id
    )
    print(approved)

    print("=" * 100)
    print("第二次调用：")
    second = enterprise_mcp_agent_service.run(
        user_request=user_request,
        user_id="admin_001",
        role="admin",
        confirmed_approval_id=approval_id,
    )

    print("status:", second["status"])
    print("tool_result:", second["tool_result"])
    print("final_answer:")
    print(second["final_answer"])

    print("=" * 100)
    print("traces:")
    for trace in second["traces"]:
        print(trace["event"], trace["message"])


if __name__ == "__main__":
    main()