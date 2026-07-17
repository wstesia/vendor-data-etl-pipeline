# Vendor Data ETL Pipeline & Warehouse

Runnable Python project that ingests vendor reports with inconsistent CSV and Excel formats, normalizes them into a shared schema, validates records, and loads clean data into a local warehouse table. The same pipeline is structured so the loader can be pointed at BigQuery from a scheduled Cloud Function.

## What It Does

- Reads mixed `.csv` and `.xlsx` vendor reports from `data/raw`
- Maps different vendor column names into one shared warehouse schema
- Converts vendor-specific units, including pounds to kilograms
- Rejects bad rows before loading clean data
- Writes rejected records with clear reasons for review
- Loads clean and rejected rows into SQLite for local runs
- Includes a Cloud Functions entry point for bucket-triggered ingestion

## Quick Start

```bash
make setup
make sample-data
make run
```

The run creates:

- `data/warehouse/vendor_metrics.db`
- `data/warehouse/clean_vendor_metrics.csv`
- `data/warehouse/rejected_records.csv`

You can also run the CLI directly:

```bash
vendor-etl --input data/raw --warehouse data/warehouse/vendor_metrics.db
```

## Tests

```bash
make test
```

The tests generate sample vendor files, run the full pipeline, verify accepted and rejected row counts, and confirm that normalized data lands in the warehouse.

## Project Structure

```text
src/vendor_etl/
  cli.py              Command line entry point
  config.py           Vendor mappings and validation constants
  extract.py          File discovery and CSV/Excel reading
  normalize.py        Shared schema normalization and unit conversion
  validate.py         Required-field and range checks
  load.py             SQLite and optional BigQuery loaders
  pipeline.py         End-to-end orchestration
  cloud_function.py   GCS-triggered Cloud Functions entry point
scripts/
  create_sample_data.py
tests/
  test_pipeline.py
```

## Shared Warehouse Schema

Clean records are loaded with these core fields:

- `vendor_id`
- `report_date`
- `product_id`
- `region`
- `quantity`
- `unit_price_usd`
- `currency`
- `weight_kg`
- `source_file`
- `source_row_number`
- `ingested_at`

Rejected records include the same normalized fields plus `rejection_reason`.

## Optional BigQuery Load

Install the GCP extras:

```bash
pip install -e ".[gcp]"
```

Then load clean records to BigQuery after a local run:

```bash
vendor-etl \
  --input data/raw \
  --warehouse data/warehouse/vendor_metrics.db \
  --bigquery-table your-project.analytics.vendor_metrics
```

## Cloud Function

`src/vendor_etl/cloud_function.py` exposes `ingest_vendor_report`, which is designed for a Cloud Storage object-finalized trigger. Set these environment variables:

- `BIGQUERY_TABLE`: destination table for clean rows
- `REJECTED_BIGQUERY_TABLE`: optional destination table for rejected rows

Example deployment outline:

```bash
gcloud functions deploy vendor-report-ingest \
  --gen2 \
  --runtime python311 \
  --region us-central1 \
  --source . \
  --entry-point ingest_vendor_report \
  --trigger-bucket YOUR_BUCKET \
  --set-env-vars BIGQUERY_TABLE=your-project.analytics.vendor_metrics
```
