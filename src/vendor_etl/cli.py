from __future__ import annotations

import argparse
from pathlib import Path

from .load import load_to_bigquery
from .pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Ingest, validate, and warehouse vendor reports.")
    parser.add_argument("--input", type=Path, default=Path("data/raw"), help="Input file or directory.")
    parser.add_argument(
        "--warehouse",
        type=Path,
        default=Path("data/warehouse/vendor_metrics.db"),
        help="SQLite warehouse path for local runs.",
    )
    parser.add_argument(
        "--clean-export",
        type=Path,
        default=Path("data/warehouse/clean_vendor_metrics.csv"),
        help="CSV export path for clean records.",
    )
    parser.add_argument(
        "--rejects-export",
        type=Path,
        default=Path("data/warehouse/rejected_records.csv"),
        help="CSV export path for rejected records.",
    )
    parser.add_argument(
        "--if-exists",
        choices=("replace", "append"),
        default="replace",
        help="SQLite table behavior when tables already exist.",
    )
    parser.add_argument(
        "--bigquery-table",
        help="Optional BigQuery table id for clean records, for example project.dataset.table.",
    )
    parser.add_argument(
        "--skip-sqlite",
        action="store_true",
        help="Skip SQLite load when only file exports or BigQuery load are needed.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = run_pipeline(
        input_path=args.input,
        warehouse_path=args.warehouse,
        clean_export_path=args.clean_export,
        rejected_export_path=args.rejects_export,
        if_exists=args.if_exists,
        load_sqlite=not args.skip_sqlite,
    )

    if args.bigquery_table:
        load_to_bigquery(result.clean_records, args.bigquery_table)

    print(f"Processed {result.files_processed} file(s)")
    print(f"Clean records: {result.clean_count}")
    print(f"Rejected records: {result.rejected_count}")
    if not args.skip_sqlite:
        print(f"Warehouse: {result.warehouse_path}")
    print(f"Clean export: {result.clean_export_path}")
    print(f"Rejected export: {result.rejected_export_path}")
    return 0
