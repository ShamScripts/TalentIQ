"""Execute the Fabric starter notebooks locally with PySpark (Parquet instead of Delta) and check parity with DuckDB Gold.
Usage: python fabric/run_local.py   (requires Java 17+ and pyspark; optional dependency, not needed for the core build)"""
import os, sys
from pathlib import Path
import duckdb, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
os.environ.update({"TALENTIQ_FABRIC_LOCAL": "1", "TALENTIQ_ROOT": str(ROOT)})
NB = ROOT / "fabric/notebooks"
ns: dict = {}
exec(compile((NB / "_common.py").read_text(encoding="utf-8"), "_common", "exec"), ns)
for nb in ["nb01_bronze_ingest.py", "nb02_silver.py", "nb03_gold.py"]:
    print(f">> {nb}")
    exec(compile((NB / nb).read_text(encoding="utf-8"), nb, "exec"), ns)
lake = ROOT / "fabric/_local_lakehouse/Tables"
con = duckdb.connect(str(ROOT / "warehouse/talentiq.duckdb"), read_only=True)
checks = []
for spark_t, duck_t in [("gold_dim_department", "dim_department"), ("gold_dim_job_role", "dim_job_role"), ("gold_dim_job_level", "dim_job_level"),
                        ("gold_dim_tenure_band", "dim_tenure_band"), ("gold_dim_work_pattern", "dim_work_pattern"), ("gold_dim_employee", "dim_employee"),
                        ("gold_fact_workforce_snapshot", "fact_workforce_snapshot")]:
    s = pd.read_parquet(lake / spark_t).sort_values(list(pd.read_parquet(lake / spark_t).columns[:1])).reset_index(drop=True)
    d = con.execute(f"SELECT * FROM gold.{duck_t}").df().sort_values(s.columns[0]).reset_index(drop=True)
    same_cols = list(s.columns) == list(d.columns)
    num = [c for c in s.columns if pd.api.types.is_numeric_dtype(s[c]) and c in d]
    diff = max((abs(s[c].astype(float).fillna(-1) - d[c].astype(float).fillna(-1)).max() for c in num), default=0)
    txt_ok = all((s[c].astype(str) == d[c].astype(str)).all() for c in s.columns if c not in num and c in d)
    checks.append({"table": duck_t, "rows_spark": len(s), "rows_duckdb": len(d), "same_columns": same_cols, "max_numeric_diff": float(diff), "text_equal": txt_ok})
res = pd.DataFrame(checks); print(res.to_string(index=False))
ok = (res.rows_spark == res.rows_duckdb).all() and res.same_columns.all() and (res.max_numeric_diff < 1e-9).all() and res.text_equal.all()
(ROOT / "fabric/local_parity_results.csv").write_text(res.to_csv(index=False), encoding="utf-8")
print("PARITY", "OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
