# %% [markdown]
# # TalentIQ | Notebook 01: Data engineering
# **Purpose:** execute the Bronze → Silver → Gold pipeline, then inspect what was built and the data quality results.
#
# **Data origin:** IBM HR Analytics Employee Attrition & Performance, a *fictional* dataset created by IBM data scientists
# (1,470 employees, 35 fields, one undated snapshot). Obtained from IBM's GitHub repository `IBM/employee-attrition-aif360`;
# licensed ODbL 1.0 / DbCL 1.0. It is **not** real employee data. All six logical source extracts below come from this one file.
#
# **Architecture (implemented):** local fallback — Python + DuckDB + Parquet. Microsoft Fabric was not verified as accessible at
# the time of build; see `00_Project_Management/STATUS.md`.

# %%
import json, subprocess, sys
from pathlib import Path
import duckdb, pandas as pd
ROOT = Path.cwd()
assert (ROOT / "04_SQL_Analytics").exists(), "run from repository root"
pd.set_option("display.width", 160)

# %% [markdown]
# ## 1. Run the pipeline (ingestion, DDL, loads, validation, analytics, exports)

# %%
res = subprocess.run([sys.executable, "02_Data_Engineering/run_pipeline.py"], capture_output=True, text=True)
print(res.stdout[:2500]); print("exit code:", res.returncode)
assert res.returncode == 0

# %% [markdown]
# ## 2. Bronze ingestion manifest (provenance and hash verification)

# %%
manifest = json.loads((ROOT / "data/bronze/_manifest.json").read_text(encoding="utf-8"))
print(json.dumps({k: v for k, v in manifest.items() if k != "extracts"}, indent=2))
pd.DataFrame(manifest["extracts"]).T

# %% [markdown]
# ## 3. Row counts by layer

# %%
con = duckdb.connect("warehouse/talentiq.duckdb", read_only=True)
counts = con.execute("""
SELECT schema_name AS layer, table_name, estimated_size AS rows
FROM duckdb_tables() ORDER BY CASE schema_name WHEN 'bronze' THEN 1 WHEN 'silver' THEN 2 ELSE 3 END, table_name
""").df()
counts["rows"] = [con.execute(f"SELECT COUNT(*) FROM {r.layer}.{r.table_name}").fetchone()[0] for r in counts.itertuples()]
counts

# %% [markdown]
# ## 4. Data quality results (executed SQL checks, `04_SQL_Analytics/04_validation.sql`)

# %%
dq = con.execute("SELECT * FROM gold.dq_results ORDER BY check_id").df()
print(dq.status.value_counts().to_dict())
dq

# %% [markdown]
# ## 5. Negative test: do the checks actually catch bad data?
# A check that has only ever passed proves little. Here we corrupt a *temporary in-memory copy* of Silver and confirm the checks fail.

# %%
tmp = duckdb.connect()
tmp.execute("ATTACH 'warehouse/talentiq.duckdb' AS src (READ_ONLY)")
tmp.execute("CREATE TABLE emp AS SELECT * FROM src.silver.employee")
tmp.execute("UPDATE emp SET years_in_current_role = years_at_company + 5 WHERE employee_number IN (1, 2)")
tmp.execute("INSERT INTO emp SELECT * FROM emp WHERE employee_number = 4")
tmp.execute("UPDATE emp SET overtime = 'Maybe' WHERE employee_number = 5")
neg = {
    "DQ19 role tenure > company tenure": tmp.execute("SELECT COUNT(*) FROM emp WHERE years_in_current_role > years_at_company").fetchone()[0],
    "DQ04 duplicate employee numbers": tmp.execute("SELECT COUNT(*) - COUNT(DISTINCT employee_number) FROM emp").fetchone()[0],
    "DQ12 invalid OverTime value": tmp.execute("SELECT COUNT(*) FROM emp WHERE overtime NOT IN ('Yes','No')").fetchone()[0],
}
print(neg)
assert neg == {"DQ19 role tenure > company tenure": 2, "DQ04 duplicate employee numbers": 1, "DQ12 invalid OverTime value": 1}
print("Negative tests passed: checks detect injected defects.")

# %% [markdown]
# ## 6. Gold star schema: sample and grain check

# %%
print(con.execute("SELECT COUNT(*), COUNT(DISTINCT employee_key) FROM gold.fact_workforce_snapshot").fetchone(), "(rows, distinct employee keys) -> grain = one row per employee")
con.execute("""
SELECT e.employee_number, d.department_name, r.job_role_name, l.job_level, t.tenure_band, w.overtime,
       f.attrition_flag, f.monthly_income, ROUND(f.internal_pay_ratio, 2) AS internal_pay_ratio, ROUND(f.satisfaction_index, 2) AS satisfaction_index
FROM gold.fact_workforce_snapshot f
JOIN gold.dim_employee e USING (employee_key) JOIN gold.dim_department d USING (department_key)
JOIN gold.dim_job_role r USING (job_role_key) JOIN gold.dim_job_level l USING (job_level_key)
JOIN gold.dim_tenure_band t USING (tenure_band_key) JOIN gold.dim_work_pattern w USING (work_pattern_key)
ORDER BY e.employee_number LIMIT 8""").df()

# %% [markdown]
# ## 7. Headline KPIs from SQL (reference values for Power BI reconciliation)

# %%
pd.read_csv("04_SQL_Analytics/output/q01_headline_kpis.csv")

# %% [markdown]
# **Notes.** The attrition rate is a *snapshot proportion* (leavers ÷ headcount in one undated snapshot), not an annual turnover rate.
# No date dimension exists because the source has no dates. `DailyRate`, `HourlyRate` and `MonthlyRate` are undocumented and do not reconcile
# with `MonthlyIncome`; they are retained in Silver for transparency and excluded from Gold and the model.
