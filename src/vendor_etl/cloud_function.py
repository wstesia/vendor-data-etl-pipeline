from __future__ import annotations

import os
import tempfile
from pathlib import Path

from .config import SUPPORTED_EXTENSIONS
from .load import load_to_bigquery
from .pipeline import run_pipeline


def ingest_vendor_report(cloud_event) -> str:
    try:
        from google.cloud import storage
    except ImportError as exc:
        raise RuntimeError("Install the GCP extras with: pip install -e '.[gcp]'") from exc

    event_data = cloud_event.data
    bucket_name = event_data["bucket"]
    object_name = event_data["name"]

    if Path(object_name).suffix.lower() not in SUPPORTED_EXTENSIONS:
        return f"Skipped unsupported object: {object_name}"

    table_id = os.environ["BIGQUERY_TABLE"]
    rejected_table_id = os.environ.get("REJECTED_BIGQUERY_TABLE")

    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        local_report = temp_path / Path(object_name).name

        storage_client = storage.Client()
        bucket = storage_client.bucket(bucket_name)
        bucket.blob(object_name).download_to_filename(local_report)

        result = run_pipeline(
            input_path=local_report,
            warehouse_path=temp_path / "vendor_metrics.db",
            clean_export_path=temp_path / "clean_vendor_metrics.csv",
            rejected_export_path=temp_path / "rejected_records.csv",
            load_sqlite=False,
        )

        load_to_bigquery(result.clean_records, table_id)
        if rejected_table_id and not result.rejected_records.empty:
            load_to_bigquery(result.rejected_records, rejected_table_id)

    return (
        f"Processed {object_name}: "
        f"{result.clean_count} clean row(s), {result.rejected_count} rejected row(s)"
    )
