from __future__ import annotations

import sqlite3

import pandas as pd

from scripts.create_sample_data import write_sample_data
from vendor_etl.pipeline import run_pipeline


def test_pipeline_normalizes_valid_rows_and_logs_rejections(tmp_path):
    raw_dir = tmp_path / "raw"
    write_sample_data(raw_dir)

    result = run_pipeline(
        input_path=raw_dir,
        warehouse_path=tmp_path / "vendor_metrics.db",
        clean_export_path=tmp_path / "clean.csv",
        rejected_export_path=tmp_path / "rejected.csv",
    )

    assert result.files_processed == 2
    assert result.clean_count == 4
    assert result.rejected_count == 5

    clean_export = pd.read_csv(result.clean_export_path)
    rejected_export = pd.read_csv(result.rejected_export_path)

    acme_row = clean_export.loc[clean_export["product_id"] == "SKU-1001"].iloc[0]
    assert round(acme_row["weight_kg"], 4) == 1.4515
    assert set(clean_export["vendor_id"]) == {"acme", "northwind"}

    rejection_text = " ".join(rejected_export["rejection_reason"].tolist())
    assert "missing product_id" in rejection_text
    assert "out-of-range quantity" in rejection_text
    assert "unsupported weight unit" in rejection_text

    with sqlite3.connect(result.warehouse_path) as connection:
        clean_count = connection.execute("SELECT COUNT(*) FROM vendor_metrics").fetchone()[0]
        rejected_count = connection.execute("SELECT COUNT(*) FROM rejected_vendor_records").fetchone()[0]

    assert clean_count == 4
    assert rejected_count == 5
