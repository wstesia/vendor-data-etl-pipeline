from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


def write_csv(records: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    records.to_csv(path, index=False)


def load_to_sqlite(
    clean_records: pd.DataFrame,
    rejected_records: pd.DataFrame,
    warehouse_path: Path,
    if_exists: str = "replace",
) -> None:
    warehouse_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(warehouse_path) as connection:
        clean_records.to_sql("vendor_metrics", connection, if_exists=if_exists, index=False)
        rejected_records.to_sql("rejected_vendor_records", connection, if_exists=if_exists, index=False)
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_vendor_metrics_vendor_date "
            "ON vendor_metrics (vendor_id, report_date)"
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_rejected_vendor_records_source "
            "ON rejected_vendor_records (source_file, source_row_number)"
        )


def load_to_bigquery(
    clean_records: pd.DataFrame,
    table_id: str,
    write_disposition: str = "WRITE_APPEND",
) -> None:
    if clean_records.empty:
        return

    try:
        from google.cloud import bigquery
    except ImportError as exc:
        raise RuntimeError("Install the GCP extras with: pip install -e '.[gcp]'") from exc

    client = bigquery.Client()
    job_config = bigquery.LoadJobConfig(write_disposition=write_disposition)
    load_job = client.load_table_from_dataframe(clean_records, table_id, job_config=job_config)
    load_job.result()
