from app.enterprise_mcp_agent.service import enterprise_mcp_agent_service


def main():
    print("resources:")
    for item in enterprise_mcp_agent_service.list_resources("customer_service"):
        print(item)

    print("=" * 100)

    resource = enterprise_mcp_agent_service.read_resource(
        uri="policy://refund",
        role="customer_service",
    )
    print("resource content:")
    print(resource)

    print("=" * 100)

    print("prompts:")
    for item in enterprise_mcp_agent_service.list_prompts():
        print(item)

    print("=" * 100)

    rendered = enterprise_mcp_agent_service.render_prompt(
        server_name="kb-mcp-server",
        prompt_name="customer_service_reply",
        arguments={
            "question": "订单未发货可以退款吗？",
            "context": resource["content"],
        },
    )
    print("rendered prompt:")
    print(rendered["prompt"])


if __name__ == "__main__":
    main()