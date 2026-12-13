class MockOrderSystem:
    def query_order_status(
        self,
        order_id: str,
    ) -> dict:
        data = {
            "10001": {
                "order_id": "10001",
                "status": "shipped",
                "amount": 299,
                "logistics": "顺丰快递，运输中",
                "can_refund": False,
            },
            "10002": {
                "order_id": "10002",
                "status": "not_paid",
                "amount": 99,
                "logistics": None,
                "can_refund": False,
            },
            "10003": {
                "order_id": "10003",
                "status": "not_shipped",
                "amount": 168,
                "logistics": None,
                "can_refund": True,
            },
        }

        return data.get(
            order_id,
            {
                "order_id": order_id,
                "status": "not_found",
                "message": "未找到该订单。",
            },
        )

    def refund_order(
        self,
        order_id: str,
        reason: str,
    ) -> dict:
        order = self.query_order_status(order_id)

        if order.get("status") == "not_found":
            return {
                "success": False,
                "message": "订单不存在，无法发起退款。",
            }

        if not order.get("can_refund"):
            return {
                "success": False,
                "message": "当前订单状态不支持直接退款，需要走售后或人工处理。",
                "order": order,
            }

        return {
            "success": True,
            "order_id": order_id,
            "refund_status": "refund_requested",
            "reason": reason,
        }


class MockCRMSystem:
    def query_customer_profile(
        self,
        mobile: str,
    ) -> dict:
        return {
            "mobile": mobile,
            "level": "VIP",
            "tags": ["高价值客户", "售后敏感"],
            "recent_orders": ["10001", "10003"],
            "risk_note": "售后问题建议优先人工跟进。",
        }


class MockKnowledgeBaseSystem:
    def search_policy(
        self,
        query: str,
    ) -> list[dict]:
        results = []

        if "退款" in query or "退" in query:
            results.append(
                {
                    "title": "退款规则",
                    "content": (
                        "订单未发货可以申请取消订单并退款；"
                        "订单已发货需要收到货后走售后流程；"
                        "超过售后期限需要人工客服介入。"
                    ),
                    "uri": "policy://refund",
                    "score": 0.92,
                }
            )

        if "物流" in query or "快递" in query:
            results.append(
                {
                    "title": "物流规则",
                    "content": (
                        "物流超过 7 天没有更新，可以联系人工客服排查；"
                        "显示签收但未收到，需要发起快递核查。"
                    ),
                    "uri": "policy://logistics",
                    "score": 0.88,
                }
            )

        if not results:
            results.append(
                {
                    "title": "默认规则",
                    "content": "暂时没有找到完全匹配的规则，需要人工客服进一步确认。",
                    "uri": "policy://default",
                    "score": 0.5,
                }
            )

        return results

    def read_resource(
        self,
        uri: str,
    ) -> str:
        if uri == "policy://refund":
            return """
# 退款规则

1. 订单未发货时，可以申请取消订单并退款。
2. 订单已发货时，需要用户收到货后走售后退货流程。
3. 生鲜、定制类商品需要根据商品规则判断。
4. 超过售后期限的订单，需要人工客服介入。
""".strip()

        if uri == "policy://logistics":
            return """
# 物流规则

1. 物流超过 7 天没有更新，可以联系人工客服排查。
2. 偏远地区配送时效可能延长。
3. 如果物流显示签收但用户未收到，需要发起快递核查。
4. 高价值订单需要优先处理。
""".strip()

        return "暂无资源内容。"