from app.ai_cost_control.schemas import ModelPrice


"""
教学版价格表。

注意：
1. 这里是为了讲课方便设置的示例价格。
2. 生产环境不要把价格写死在代码里。
3. 应该从数据库、配置中心或官方价格同步任务读取。
"""


MODEL_PRICES = {
    "demo-fast-model": ModelPrice(
        provider="demo-provider",
        model="demo-fast-model",
        input_price_per_1m=0.15,
        cached_input_price_per_1m=0.03,
        output_price_per_1m=0.60,
    ),
    "demo-smart-model": ModelPrice(
        provider="demo-provider",
        model="demo-smart-model",
        input_price_per_1m=1.25,
        cached_input_price_per_1m=0.25,
        output_price_per_1m=5.00,
    ),
}


class PricingService:
    def get_price(
        self,
        model: str,
    ) -> ModelPrice:
        if model not in MODEL_PRICES:
            raise ValueError(
                f"未配置模型价格：{model}"
            )

        return MODEL_PRICES[model]

    def estimate_cost(
        self,
        model: str,
        input_tokens: int,
        output_tokens: int,
        cached_input_tokens: int = 0,
        reasoning_tokens: int = 0,
    ) -> float:
        price = self.get_price(model)

        cost = (
            input_tokens / 1_000_000 * price.input_price_per_1m
            + cached_input_tokens / 1_000_000 * price.cached_input_price_per_1m
            + output_tokens / 1_000_000 * price.output_price_per_1m
            + reasoning_tokens / 1_000_000 * price.reasoning_price_per_1m
        )

        return round(cost, 8)


pricing_service = PricingService()