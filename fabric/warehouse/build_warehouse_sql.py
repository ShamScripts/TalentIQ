"""Generate fabric/warehouse/01_load_gold_warehouse.sql: a Spark-free way to load the Gold star schema into a
Fabric Warehouse with T-SQL COPY INTO from Parquet files in the Lakehouse (OneLake source, a preview feature).
Table definitions are taken from the local DuckDB warehouse so they always match the frozen core.
Usage: python fabric/warehouse/build_warehouse_sql.py"""
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[2]
TABLES = ["dim_department", "dim_job_role", "dim_job_level", "dim_tenure_band", "dim_work_pattern", "dim_employee",
          "fact_workforce_snapshot", "fact_retention_risk"]
TYPES = {"INTEGER": "INT", "BIGINT": "BIGINT", "DOUBLE": "FLOAT", "FLOAT": "REAL", "BOOLEAN": "BIT",
         "VARCHAR": "VARCHAR(200)", "DATE": "DATE", "TIMESTAMP": "DATETIME2(6)", "TIMESTAMP WITH TIME ZONE": "DATETIME2(6)"}


def t_sql_type(t: str) -> str:
    if t.startswith("DECIMAL"):
        return t
    return TYPES[t]


con = duckdb.connect(str(ROOT / "warehouse/talentiq.duckdb"), read_only=True)
k = con.execute("SELECT COUNT(*), SUM(attrition_flag), ROUND(AVG(attrition_flag)*100, 2) FROM gold.fact_workforce_snapshot").fetchone()
out = ["-- TalentIQ | Fabric Warehouse load of the Gold star schema WITHOUT Spark (generated; do not edit by hand).",
       "-- Run in a Fabric Warehouse (e.g. talentiq_wh) in workspace TalentIQ. Source: Parquet files uploaded to the",
       "-- Lakehouse talentiq_lh under Files/gold/ (data/gold/*.parquet from the repo).",
       "-- Replace <workspace> and <lakehouse> in the OneLake URLs below (e.g. TalentIQ and talentiq_lh.Lakehouse);",
       "-- do not commit the filled-in version if it contains IDs. COPY INTO from OneLake is a Fabric preview feature.",
       f"-- Expected after load: fact_workforce_snapshot {k[0]} rows, {int(k[1])} leavers, attrition {k[2]}%.", ""]
for t in TABLES:
    cols = con.execute("SELECT column_name, data_type FROM information_schema.columns WHERE table_schema='gold' "
                       "AND table_name=? ORDER BY ordinal_position", [t]).fetchall()
    n = con.execute(f"SELECT COUNT(*) FROM gold.{t}").fetchone()[0]
    out.append(f"-- {t}: {n} rows")
    out.append(f"DROP TABLE IF EXISTS dbo.{t};")
    out.append(f"CREATE TABLE dbo.{t} (\n    " + ",\n    ".join(f"{c} {t_sql_type(d)}" for c, d in cols) + "\n);")
    out.append(f"COPY INTO dbo.{t}\nFROM 'https://onelake.dfs.fabric.microsoft.com/<workspace>/<lakehouse>/Files/gold/{t}.parquet'\n"
               "WITH (FILE_TYPE = 'PARQUET');\n")
out.append("-- Validation (compare with 04_SQL_Analytics/output/q01_headline_kpis.csv)")
out.append("SELECT 'fact_workforce_snapshot' AS t, COUNT(*) AS n FROM dbo.fact_workforce_snapshot")
for t in TABLES[:-2] + ["fact_retention_risk"]:
    out.append(f"UNION ALL SELECT '{t}', COUNT(*) FROM dbo.{t}")
out[-1] += ";"
out.append("SELECT COUNT(*) AS headcount, SUM(attrition_flag) AS leavers,\n"
           "       ROUND(AVG(CAST(attrition_flag AS FLOAT)) * 100, 2) AS attrition_rate_pct FROM dbo.fact_workforce_snapshot;")
(ROOT / "fabric/warehouse/01_load_gold_warehouse.sql").write_text("\n".join(out) + "\n", encoding="utf-8")
print("written", len(TABLES), "tables;", k)
