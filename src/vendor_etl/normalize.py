from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

import pandas as pd

from .config import CLEAN_COLUMNS, SUPPORTED_WEIGHT_UNITS, VENDOR_MAPPINGS, VendorMapping
from .extract import read_report

LB_TO_KG = 0.45359237


def detect_vendor(path: Path) -> VendorMapping:
    filename = path.name.lower()
    for mapping in VENDOR_MAPPINGS:
        if any(keyword in filename for keyword in mapping.filename_keywords):
            return mapping
    raise ValueError(f"No vendor mapping found for {path.name}")


def normalize_report(path: Path) -> pd.DataFrame:
    mapping = detect_vendor(path)
    raw = read_report(path)
    ingested_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    weight_unit = _optional_text(raw, mapping, "weight_unit", mapping.default_weight_unit)
    weight_kg = _convert_weight(
        _required_number(raw, mapping, "weight"),
        weight_unit,
    )

    normalized = pd.DataFrame(
        {
            "vendor_id": mapping.vendor_id,
            "report_date": _parse_date(_required_series(raw, mapping, "report_date")),
            "product_id": _required_text(raw, mapping, "product_id"),
            "region": _required_text(raw, mapping, "region"),
            "quantity": _required_number(raw, mapping, "quantity"),
            "unit_price_usd": _required_number(raw, mapping, "unit_price_usd"),
            "currency": _optional_text(raw, mapping, "currency", mapping.default_currency).str.upper(),
            "weight_kg": weight_kg,
            "weight_unit": weight_unit.str.lower(),
            "source_file": path.name,
            "source_row_number": raw.index + 2,
            "ingested_at": ingested_at,
        }
    )
    return normalized[CLEAN_COLUMNS]


def _required_series(raw: pd.DataFrame, mapping: VendorMapping, field: str) -> pd.Series:
    column = _resolve_column(raw.columns, mapping.columns[field])
    if column is None:
        expected = ", ".join(mapping.columns[field])
        raise ValueError(f"{mapping.vendor_id} report is missing a required column for {field}: {expected}")
    return raw[column]


def _required_text(raw: pd.DataFrame, mapping: VendorMapping, field: str) -> pd.Series:
    return _clean_text(_required_series(raw, mapping, field))


def _optional_text(raw: pd.DataFrame, mapping: VendorMapping, field: str, default: str) -> pd.Series:
    column = _resolve_column(raw.columns, mapping.columns.get(field, ()))
    if column is None:
        return pd.Series([default] * len(raw), index=raw.index, dtype="string")
    return _clean_text(raw[column]).fillna(default).replace("", default)


def _required_number(raw: pd.DataFrame, mapping: VendorMapping, field: str) -> pd.Series:
    return pd.to_numeric(_required_series(raw, mapping, field), errors="coerce")


def _parse_date(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, errors="coerce").dt.strftime("%Y-%m-%d")


def _clean_text(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip()


def _resolve_column(columns: Iterable[str], aliases: Iterable[str]) -> str | None:
    canonical_to_original = {_canonical_name(column): column for column in columns}
    for alias in aliases:
        match = canonical_to_original.get(_canonical_name(alias))
        if match is not None:
            return match
    return None


def _canonical_name(value: object) -> str:
    return "".join(char for char in str(value).lower() if char.isalnum())


def _convert_weight(weight: pd.Series, units: pd.Series) -> pd.Series:
    normalized_units = units.astype("string").str.lower().str.strip()
    converted = pd.Series(pd.NA, index=weight.index, dtype="Float64")

    kg_mask = normalized_units.isin({"kg", "kilogram", "kilograms"})
    lb_mask = normalized_units.isin({"lb", "lbs", "pound", "pounds"})
    unsupported_mask = ~normalized_units.isin(SUPPORTED_WEIGHT_UNITS)

    converted.loc[kg_mask] = weight.loc[kg_mask]
    converted.loc[lb_mask] = weight.loc[lb_mask] * LB_TO_KG
    converted.loc[unsupported_mask] = pd.NA
    return converted
