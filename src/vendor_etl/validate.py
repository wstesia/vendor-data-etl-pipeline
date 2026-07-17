from __future__ import annotations

from typing import Any

import pandas as pd

from .config import CLEAN_COLUMNS, REQUIRED_FIELDS, SUPPORTED_WEIGHT_UNITS, VALID_CURRENCIES


def validate_records(records: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rejection_reasons: list[str] = []
    accepted_indices: list[int] = []
    rejected_indices: list[int] = []

    for index, row in records.iterrows():
        reasons = _row_rejection_reasons(row)
        if reasons:
            rejected_indices.append(index)
            rejection_reasons.append("; ".join(reasons))
        else:
            accepted_indices.append(index)

    clean = records.loc[accepted_indices, CLEAN_COLUMNS].reset_index(drop=True)
    rejected = records.loc[rejected_indices, CLEAN_COLUMNS].reset_index(drop=True)
    rejected["rejection_reason"] = rejection_reasons
    return clean, rejected


def _row_rejection_reasons(row: pd.Series) -> list[str]:
    reasons: list[str] = []

    for field in REQUIRED_FIELDS:
        if _missing(row.get(field)):
            reasons.append(f"missing {field}")

    quantity = row.get("quantity")
    if not _missing(quantity) and (quantity <= 0 or quantity > 1_000_000):
        reasons.append("out-of-range quantity")

    unit_price = row.get("unit_price_usd")
    if not _missing(unit_price) and (unit_price <= 0 or unit_price > 50_000):
        reasons.append("out-of-range unit_price_usd")

    weight = row.get("weight_kg")
    if not _missing(weight) and (weight <= 0 or weight > 1_000):
        reasons.append("out-of-range weight_kg")

    currency = row.get("currency")
    if not _missing(currency) and str(currency).upper() not in VALID_CURRENCIES:
        reasons.append("unsupported currency")

    weight_unit = row.get("weight_unit")
    if not _missing(weight_unit) and str(weight_unit).lower() not in SUPPORTED_WEIGHT_UNITS:
        reasons.append("unsupported weight unit")

    return reasons


def _missing(value: Any) -> bool:
    if value is None:
        return True
    if pd.isna(value):
        return True
    if isinstance(value, str) and not value.strip():
        return True
    return False
