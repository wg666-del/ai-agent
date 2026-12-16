import csv
from io import StringIO
from pathlib import Path

from app.data_analysis_multi_agent.sample_data import (
    SALES_SAMPLE_CSV,
    ensure_sample_csv,
)
from app.data_analysis_multi_agent.schemas import (
    DataQualityReport,
    SalesRecord,
)


REQUIRED_FIELDS = [
    "date",
    "month",
    "channel",
    "product",
    "revenue",
    "orders",
    "visitors",
    "ad_spend",
    "refunds",
    "satisfaction",
]


class SalesDataLoader:
    def load_from_text(
        self,
        csv_text: str,
    ) -> tuple[list[SalesRecord], DataQualityReport]:
        reader = csv.DictReader(
            StringIO(csv_text)
        )

        return self._parse_rows(
            rows=list(reader),
            fieldnames=reader.fieldnames or [],
        )

    def load_sample(
        self,
    ) -> tuple[list[SalesRecord], DataQualityReport]:
        ensure_sample_csv()
        return self.load_from_text(SALES_SAMPLE_CSV)

    def load_from_file(
        self,
        file_path: str,
    ) -> tuple[list[SalesRecord], DataQualityReport]:
        text = Path(file_path).read_text(
            encoding="utf-8"
        )

        return self.load_from_text(text)

    def _parse_rows(
        self,
        rows: list[dict],
        fieldnames: list[str],
    ) -> tuple[list[SalesRecord], DataQualityReport]:
        missing_fields = [
            field for field in REQUIRED_FIELDS
            if field not in fieldnames
        ]

        warnings: list[str] = []

        if missing_fields:
            return [], DataQualityReport(
                row_count=0,
                missing_fields=missing_fields,
                warnings=[
                    "CSV 缺少必要字段，无法继续分析。"
                ],
            )

        records: list[SalesRecord] = []

        for index, row in enumerate(rows, start=1):
            try:
                records.append(
                    SalesRecord(
                        date=row["date"],
                        month=row["month"],
                        channel=row["channel"],
                        product=row["product"],
                        revenue=float(row["revenue"]),
                        orders=int(row["orders"]),
                        visitors=int(row["visitors"]),
                        ad_spend=float(row["ad_spend"]),
                        refunds=int(row["refunds"]),
                        satisfaction=float(row["satisfaction"]),
                    )
                )
            except Exception as exc:
                warnings.append(
                    f"第 {index} 行解析失败：{exc}"
                )

        if not records:
            warnings.append(
                "没有解析到有效数据。"
            )

        return records, DataQualityReport(
            row_count=len(records),
            missing_fields=[],
            warnings=warnings,
        )