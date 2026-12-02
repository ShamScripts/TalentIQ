"""Generate and load the SYNTHETIC training-effectiveness demo (run after run_pipeline.py).
Usage: python 02_Data_Engineering/load_training_demo.py"""
import os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); os.chdir(ROOT)
import duckdb
from talentiq import training_demo
from talentiq.log import get_logger
log = get_logger("load_training_demo")
training_demo.main()
con = duckdb.connect("warehouse/talentiq.duckdb")
parts = re.split(r"^-- name:\s*(\w+)\s*$", (ROOT / "04_SQL_Analytics/07_training_demo.sql").read_text(encoding="utf-8"), flags=re.M)
con.execute(parts[0])
out = ROOT / "04_SQL_Analytics/output"; ok = True
for name, body in zip(parts[1::2], parts[2::2]):
    df = con.execute(body).df(); df.to_csv(out / f"{name}.csv", index=False)
    log.info("%s\n%s", name, df.to_string(index=False))
    if name == "q17_training_demo_dq":
        ok = bool((df.failed_records == 0).all())
for t in ["dim_training_programme", "fact_training_enrolment"]:
    df = con.execute(f"SELECT * FROM demo.{t}").df()
    for c in df.columns:
        if df[c].dtype.kind == "f" and df[c].dropna().apply(float.is_integer).all() and c.endswith(("_flag", "_key", "_seq")):
            df[c] = df[c].astype("Int64")
    df.to_csv(ROOT / f"data/gold/demo_{t}.csv", index=False); df.to_parquet(ROOT / f"data/gold/demo_{t}.parquet", index=False)
log.info("training demo load %s", "OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
