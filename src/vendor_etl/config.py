from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class VendorMapping:
    vendor_id: str
    filename_keywords: tuple[str, ...]
    columns: Mapping[str, tuple[str, ...]]
    default_currency: str = "USD"
    default_weight_unit: str = "kg"


VENDOR_MAPPINGS: tuple[VendorMapping, ...] = (
    VendorMapping(
        vendor_id="acme",
        filename_keywords=("acme",),
        columns={
            "product_id": ("SKU", "Product ID", "Item"),
            "report_date": ("Report Date", "Date", "Reporting Day"),
            "quantity": ("Qty Sold", "Quantity", "Units Sold"),
            "unit_price_usd": ("Unit Price", "Price USD", "Unit Price USD"),
            "currency": ("Currency",),
            "weight": ("Weight", "Weight (lb)", "Shipping Weight"),
            "weight_unit": ("Weight Unit", "Unit"),
            "region": ("Region", "Sales Region", "Market"),
        },
        default_weight_unit="lb",
    ),
    VendorMapping(
        vendor_id="northwind",
        filename_keywords=("northwind", "north_wind"),
        columns={
            "product_id": ("item_id", "product_code", "sku"),
            "report_date": ("reporting_day", "report_date", "date"),
            "quantity": ("units_sold", "units", "quantity"),
            "unit_price_usd": ("price_usd", "unit_price_usd", "unit_price"),
            "currency": ("currency",),
            "weight": ("weight_kg", "weight", "package_weight"),
            "weight_unit": ("weight_unit", "unit"),
            "region": ("sales_region", "region", "market"),
        },
        default_weight_unit="kg",
    ),
)

SUPPORTED_EXTENSIONS = {".csv", ".xlsx"}

CLEAN_COLUMNS = [
    "vendor_id",
    "report_date",
    "product_id",
    "region",
    "quantity",
    "unit_price_usd",
    "currency",
    "weight_kg",
    "weight_unit",
    "source_file",
    "source_row_number",
    "ingested_at",
]

REQUIRED_FIELDS = [
    "vendor_id",
    "report_date",
    "product_id",
    "region",
    "quantity",
    "unit_price_usd",
    "currency",
    "weight_kg",
]

VALID_CURRENCIES = {"USD"}
SUPPORTED_WEIGHT_UNITS = {"kg", "kilogram", "kilograms", "lb", "lbs", "pound", "pounds"}
