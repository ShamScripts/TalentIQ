"""TalentIQ end-to-end data pipeline (local fallback architecture: Python + DuckDB + Parquet).

Steps: Bronze ingestion -> SQL DDL -> Bronze/Silver load -> Gold load -> DQ validation ->
analytics queries -> Gold exports (Parquet + CSV for Power BI). Writes a run log.

Run from the repository root:  python 02_Data_Engineering/run_pipeline.py
Exit code is non-zero if any DQ check FAILS.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
SQL = ROOT / "04_SQL_Analytics"
OUT = SQL / "output"
GOLD = ROOT / "data/gold"
DB = ROOT / "warehouse/talentiq.duckdb"
LOG = ROOT / "02_Data_Engineering/logs"

GOLD_TABLES = ["dim_employee", "dim_department", "dim_job_role", "dim_job_level",
               "dim_tenure_band", "dim_work_pattern", "fact_workforce_snapshot"]


def run_script(con: duckdb.DuckDBPyConnection, path: Path, log: list[str]) -> None:
    t = time.time()
    con.execute(path.read_text(encoding="utf-8"))
    log.append(f"executed {path.relative_to(ROOT)} in {time.time() - t:.2f}s")


def main() -> int:
    log: list[str] = [f"run started {datetime.now(timezone.utc).isoformat(timespec='seconds')}"]
    res = subprocess.run([sys.executable, str(ROOT / "02_Data_Engineering/ingest_bronze.py")],
                         capture_output=True, text=True, cwd=ROOT)
    log.append(res.stdout.strip())
    if res.returncode != 0:
        print("\n".join(log), res.stderr)
        return 1

    DB.parent.mkdir(parents=True, exist_ok=True)
    if DB.exists():
        DB.unlink()
    con = duckdb.connect(str(DB))
    import os
    os.chdir(ROOT)  # SQL uses repo-relative parquet paths
    for name in ["01_ddl.sql", "02_load_bronze_silver.sql", "03_load_gold.sql"]:
        run_script(con, SQL / name, log)

    # Validation
    con.execute((SQL / "04_validation.sql").read_text(encoding="utf-8"))
    dq = con.execute("SELECT * FROM gold.dq_results ORDER BY check_id").df()
    OUT.mkdir(parents=True, exist_ok=True)
    dq.to_csv(OUT / "dq_results.csv", index=False)
    log.append(f"executed 04_validation.sql: {len(dq)} checks, "
               f"{(dq.status == 'PASS').sum()} PASS, {(dq.status == 'FAIL').sum()} FAIL, {(dq.status == 'INFO').sum()} INFO")

    # Analytics: split by '-- name:' markers
    text = (SQL / "05_analytics.sql").read_text(encoding="utf-8")
    blocks = re.split(r"^-- name:\s*(\w+)\s*$", text, flags=re.M)
    for name, body in zip(blocks[1::2], blocks[2::2]):
        df = con.execute(body).df()
        df.to_csv(OUT / f"{name}.csv", index=False)
        log.append(f"analytics {name}: {len(df)} rows -> 04_SQL_Analytics/output/{name}.csv")

    # Gold exports
    GOLD.mkdir(parents=True, exist_ok=True)
    counts = {}
    for t in GOLD_TABLES:
        df = con.execute(f"SELECT * FROM gold.{t} ORDER BY 1").df()  # deterministic row order for reproducible files
        df.to_parquet(GOLD / f"{t}.parquet", index=False)
        df.to_csv(GOLD / f"{t}.csv", index=False)
        counts[t] = len(df)
    log.append(f"gold exports: {json.dumps(counts)}")
    # Wide modelling view for EDA/ML (Silver-derived, one row per employee)
    wide = con.execute("""
        SELECT e.*, p.monthly_income, p.percent_salary_hike, p.stock_option_level,
               pf.performance_rating, pf.job_involvement, pf.job_satisfaction, pf.environment_satisfaction,
               pf.relationship_satisfaction, pf.work_life_balance, t.training_times_last_year,
               f.internal_pay_ratio, f.satisfaction_index, x.attrition_flag
        FROM silver.employee e JOIN silver.payroll p USING (employee_number)
        JOIN silver.performance pf USING (employee_number) JOIN silver.training t USING (employee_number)
        JOIN silver.exit x USING (employee_number)
        JOIN gold.dim_employee de ON de.employee_number = e.employee_number
        JOIN gold.fact_workforce_snapshot f ON f.employee_key = de.employee_key
        ORDER BY e.employee_number""").df().drop(columns=["_batch_id"])
    wide.to_parquet(ROOT / "data/silver/employee_model_base.parquet", index=False)
    log.append(f"silver/employee_model_base.parquet: {wide.shape}")
    con.close()

    LOG.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    log.append(f"run finished {datetime.now(timezone.utc).isoformat(timespec='seconds')}")
    (LOG / f"pipeline_run_{stamp}.log").write_text("\n".join(log) + "\n", encoding="utf-8")
    print("\n".join(log))
    print(dq.to_string(index=False))
    return 1 if (dq.status == "FAIL").any() else 0


if __name__ == "__main__":
    sys.exit(main())
