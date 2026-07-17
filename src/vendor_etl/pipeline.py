from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from .extract import list_report_files
from .load import load_to_sqlite, write_csv
from .normalize import normalize_report
from .validate import validate_records


@dataclass(frozen=True)
class PipelineResult:
    files_processed: int
    clean_count: int
    rejected_count: int
    warehouse_path: Path
    clean_export_path: Path
    rejected_export_path: Path
    clean_records: pd.DataFrame
    rejected_records: pd.DataFrame


def run_pipeline(
    input_path: Path,
    warehouse_path: Path,
    clean_export_path: Path,
    rejected_export_path: Path,
    if_exists: str = "replace",
    load_sqlite: bool = True,
) -> PipelineResult:
    files = list_report_files(input_path)
    if not files:
        raise FileNotFoundError(f"No supported vendor reports found in {input_path}")

    normalized_batches = [normalize_report(path) for path in files]
    normalized = pd.concat(normalized_batches, ignore_index=True)
    clean_records, rejected_records = validate_records(normalized)

    write_csv(clean_records, clean_export_path)
    write_csv(rejected_records, rejected_export_path)

    if load_sqlite:
        load_to_sqlite(clean_records, rejected_records, warehouse_path, if_exists=if_exists)

    return PipelineResult(
        files_processed=len(files),
        clean_count=len(clean_records),
        rejected_count=len(rejected_records),
        warehouse_path=warehouse_path,
        clean_export_path=clean_export_path,
        rejected_export_path=rejected_export_path,
        clean_records=clean_records,
        rejected_records=rejected_records,
    )
