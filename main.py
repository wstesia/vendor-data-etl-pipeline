from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from vendor_etl.cloud_function import ingest_vendor_report

__all__ = ["ingest_vendor_report"]
