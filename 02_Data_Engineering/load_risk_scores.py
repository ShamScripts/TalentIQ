"""Load model risk scores into Gold (run after notebook 03). Usage: python 02_Data_Engineering/load_risk_scores.py"""
import os, re, sys
from pathlib import Path
import duckdb
ROOT = Path(__file__).resolve().parents[1]; os.chdir(ROOT)
con = duckdb.connect("warehouse/talentiq.duckdb")
text = (ROOT / "04_SQL_Analytics/06_load_risk.sql").read_text(encoding="utf-8")
parts = re.split(r"^-- name:\s*(\w+)\s*$", text, flags=re.M)
con.execute(parts[0])
out = ROOT / "04_SQL_Analytics/output"
for name, body in zip(parts[1::2], parts[2::2]):
    df = con.execute(body).df(); df.to_csv(out / f"{name}.csv", index=False); print(name); print(df.to_string(index=False))
v = con.execute(parts[2]).fetchone()
ok = v[0] == v[1] and v[2] == 0 and v[3] == 0
df = con.execute("SELECT * FROM gold.fact_retention_risk").df()
df.to_parquet(ROOT / "data/gold/fact_retention_risk.parquet", index=False); df.to_csv(ROOT / "data/gold/fact_retention_risk.csv", index=False)
print("risk load", "OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
