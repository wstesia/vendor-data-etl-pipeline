from __future__ import annotations

from pathlib import Path

import pandas as pd


def write_sample_data(raw_dir: Path) -> list[Path]:
    raw_dir.mkdir(parents=True, exist_ok=True)

    acme = pd.DataFrame(
        [
            {
                "SKU": "SKU-1001",
                "Report Date": "2026-03-01",
                "Qty Sold": 42,
                "Unit Price": 12.50,
                "Currency": "USD",
                "Weight": 3.2,
                "Weight Unit": "lb",
                "Region": "Midwest",
            },
            {
                "SKU": "SKU-1002",
                "Report Date": "2026-03-01",
                "Qty Sold": 18,
                "Unit Price": 8.75,
                "Currency": "USD",
                "Weight": 1.1,
                "Weight Unit": "lb",
                "Region": "West",
            },
            {
                "SKU": "SKU-1003",
                "Report Date": "2026-03-02",
                "Qty Sold": 0,
                "Unit Price": 15.00,
                "Currency": "USD",
                "Weight": 2.2,
                "Weight Unit": "lb",
                "Region": "South",
            },
            {
                "SKU": "",
                "Report Date": "2026-03-02",
                "Qty Sold": 7,
                "Unit Price": 6.25,
                "Currency": "USD",
                "Weight": 1.0,
                "Weight Unit": "lb",
                "Region": "East",
            },
            {
                "SKU": "SKU-1005",
                "Report Date": "2026-03-03",
                "Qty Sold": 11,
                "Unit Price": 20.00,
                "Currency": "USD",
                "Weight": 12.0,
                "Weight Unit": "oz",
                "Region": "Midwest",
            },
        ]
    )

    northwind = pd.DataFrame(
        [
            {
                "item_id": "NW-2001",
                "reporting_day": "2026-03-01",
                "units_sold": 25,
                "price_usd": 19.40,
                "weight_kg": 0.80,
                "sales_region": "Northeast",
            },
            {
                "item_id": "NW-2002",
                "reporting_day": "2026-03-01",
                "units_sold": 9,
                "price_usd": 155.00,
                "weight_kg": 2.40,
                "sales_region": "West",
            },
            {
                "item_id": "NW-2003",
                "reporting_day": "2026-03-02",
                "units_sold": -4,
                "price_usd": 4.50,
                "weight_kg": 0.25,
                "sales_region": "South",
            },
            {
                "item_id": "NW-2004",
                "reporting_day": "2026-03-03",
                "units_sold": 14,
                "price_usd": None,
                "weight_kg": 0.75,
                "sales_region": "Midwest",
            },
        ]
    )

    acme_path = raw_dir / "acme_march_2026.csv"
    northwind_path = raw_dir / "northwind_march_2026.xlsx"
    acme.to_csv(acme_path, index=False)
    northwind.to_excel(northwind_path, index=False)
    return [acme_path, northwind_path]


def main() -> int:
    paths = write_sample_data(Path("data/raw"))
    for path in paths:
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
