"""Bronze ingestion: land the raw IBM HR file as immutable logical source extracts.

The IBM dataset is one flat file. To mirror the brief's source systems (HRMS, Payroll,
Performance Reviews, Training Records, Exit Data) it is split into logical extracts that
all share ONE common origin. This is disclosed everywhere; no records are joined across
unrelated datasets and nothing is synthesised.

Run from the repository root:  python 02_Data_Engineering/ingest_bronze.py
"""
from __future__ import annotations

import hashlib
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "01_Raw_Datasets/ibm_hr_attrition/emp_attrition.csv"
BRONZE = ROOT / "data/bronze"
EXPECTED_SHA256 = "a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659"
EXPECTED_ROWS = 1470
SOURCE_URL = "https://raw.githubusercontent.com/IBM/employee-attrition-aif360/master/data/emp_attrition.csv"

# Logical source system -> columns (EmployeeNumber is the shared business key)
EXTRACTS: dict[str, list[str]] = {
    "hrms": [
        "EmployeeNumber", "Age", "Gender", "MaritalStatus", "Education", "EducationField",
        "Department", "JobRole", "JobLevel", "BusinessTravel", "DistanceFromHome", "OverTime",
        "NumCompaniesWorked", "TotalWorkingYears", "YearsAtCompany", "YearsInCurrentRole",
        "YearsSinceLastPromotion", "YearsWithCurrManager", "EmployeeCount", "Over18", "StandardHours",
    ],
    "payroll": [
        "EmployeeNumber", "MonthlyIncome", "PercentSalaryHike", "StockOptionLevel",
        "DailyRate", "HourlyRate", "MonthlyRate",
    ],
    "performance_reviews": ["EmployeeNumber", "PerformanceRating", "JobInvolvement"],
    "engagement_survey": [
        "EmployeeNumber", "JobSatisfaction", "EnvironmentSatisfaction",
        "RelationshipSatisfaction", "WorkLifeBalance",
    ],
    "training_records": ["EmployeeNumber", "TrainingTimesLastYear"],
    "exit_data": ["EmployeeNumber", "Attrition"],
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    digest = sha256(RAW)
    if digest != EXPECTED_SHA256:
        print(f"FAIL: raw file hash {digest} != expected {EXPECTED_SHA256}")
        return 1
    df = pd.read_csv(RAW, encoding="utf-8-sig")
    if len(df) != EXPECTED_ROWS:
        print(f"FAIL: expected {EXPECTED_ROWS} rows, got {len(df)}")
        return 1
    covered = {c for cols in EXTRACTS.values() for c in cols}
    missing = set(df.columns) - covered
    if missing:
        print(f"FAIL: columns not routed to any extract: {missing}")
        return 1

    BRONZE.mkdir(parents=True, exist_ok=True)
    batch_id = str(uuid.uuid4())
    ingested_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    manifest = {
        "batch_id": batch_id, "ingested_at_utc": ingested_at, "source_file": str(RAW.relative_to(ROOT)),
        "source_url": SOURCE_URL, "source_sha256": digest, "source_rows": len(df),
        "source_columns": len(df.columns), "license": "ODbL 1.0 / DbCL 1.0",
        "note": "All extracts derive from one fictional IBM dataset; logical split only.",
        "extracts": {},
    }
    for name, cols in EXTRACTS.items():
        out = df[cols].copy()
        out["_batch_id"] = batch_id
        out["_ingested_at_utc"] = ingested_at
        out["_source_file"] = RAW.name
        out["_source_sha256"] = digest
        target = BRONZE / f"{name}.parquet"
        out.to_parquet(target, index=False)
        manifest["extracts"][name] = {"file": str(target.relative_to(ROOT)), "rows": len(out),
                                      "business_columns": len(cols)}
        print(f"bronze.{name}: {len(out)} rows, {len(cols)} columns -> {target.relative_to(ROOT)}")
    (BRONZE / "_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"OK batch {batch_id} sha256 verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
