class SimpleTokenCounter:
    """
    教学版 Token 估算器。

    真实生产环境可以替换成：
    1. tiktoken
    2. 模型供应商返回的 usage
    3. LangChain AIMessage.usage_metadata
    4. LangSmith usage_metadata
    """

    def estimate_tokens(
        self,
        text: str,
    ) -> int:
        if not text:
            return 0

        chinese_chars = sum(
            1 for char in text
            if "\u4e00" <= char <= "\u9fff"
        )

        other_chars = len(text) - chinese_chars

        # 中文大致按 1 字 1 token 估算。
        # 英文和符号粗略按 4 字符 1 token。
        return chinese_chars + max(1, other_chars // 4)

    def estimate_messages_tokens(
        self,
        messages: list[dict],
    ) -> int:
        total = 0

        for message in messages:
            total += self.estimate_tokens(
                message.get("content", "")
            )
            total += 4

        return total


token_counter = SimpleTokenCounter()