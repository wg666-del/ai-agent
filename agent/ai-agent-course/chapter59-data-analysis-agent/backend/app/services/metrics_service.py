from collections import defaultdict


def calculate_metrics(rows: list[dict]) -> list[dict]:
    total_sales = sum(row["sales"] for row in rows)
    total_orders = sum(row["orders"] for row in rows)

    average_order_value = (
        total_sales / total_orders
        if total_orders
        else 0
    )

    return [
        {
            "name": "销售总额",
            "value": round(total_sales, 2),
            "unit": "元",
        },
        {
            "name": "订单总量",
            "value": total_orders,
            "unit": "单",
        },
        {
            "name": "平均订单金额",
            "value": round(average_order_value, 2),
            "unit": "元/单",
        },
    ]


def build_sales_chart(rows: list[dict]) -> dict:
    sales_by_month: dict[str, float] = defaultdict(float)

    for row in rows:
        sales_by_month[row["month"]] += row["sales"]

    months = sorted(sales_by_month.keys())

    return {
        "type": "line",
        "title": "月度销售额趋势",
        "x_axis": months,
        "series": [
            {
                "name": "销售额",
                "data": [
                    sales_by_month[month]
                    for month in months
                ],
            }
        ],
    }