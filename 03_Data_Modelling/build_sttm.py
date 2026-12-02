"""Generate the field-level Source-to-Target Mapping (xlsx + md) and verify it against the live warehouse."""
from pathlib import Path
import duckdb, pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
PROV = "IBM HR Analytics Attrition (fictional), emp_attrition.csv, sha256 a5c31e38..., ODbL/DbCL"
# source_field, extract, target (table.column or 'not loaded'), transformation, validation (DQ ids)
M = [
 ("EmployeeNumber", "hrms", "dim_employee.employee_number; surrogate employee_key = ROW_NUMBER() by employee_number", "CAST INTEGER", "DQ04 unique, DQ05"),
 ("Age", "hrms", "dim_employee.age, dim_employee.age_band", "CAST INTEGER; band 18-24/25-34/35-44/45-54/55+", "DQ15 18-70, DQ23"),
 ("Gender", "hrms", "dim_employee.gender", "TRIM; audit-only (excluded from model)", "DQ11 allowed values"),
 ("MaritalStatus", "hrms", "dim_employee.marital_status", "TRIM; audit-only (excluded from model)", "DQ06 not null"),
 ("Education", "hrms", "dim_employee.education_level, education_label", "CAST; decode 1 Below College..5 Doctor", "DQ14 1-5, DQ06"),
 ("EducationField", "hrms", "dim_employee.education_field", "TRIM", "DQ06"),
 ("Department", "hrms", "dim_department.department_name -> fact.department_key", "TRIM; distinct -> surrogate key", "DQ10 allowed values, DQ24 RI"),
 ("JobRole", "hrms", "dim_job_role.job_role_name -> fact.job_role_key", "TRIM; distinct -> surrogate key", "DQ24 RI"),
 ("JobLevel", "hrms", "dim_job_level.job_level, level_band -> fact.job_level_key", "CAST; band 1 Entry, 2-3 Intermediate, 4-5 Senior", "DQ14 1-5"),
 ("BusinessTravel", "hrms", "dim_work_pattern.business_travel", "Travel_Rarely -> 'Travel Rarely' etc.", "DQ06 (unmapped -> NULL caught)"),
 ("OverTime", "hrms", "dim_work_pattern.overtime", "TRIM", "DQ12 Yes/No"),
 ("DistanceFromHome", "hrms", "dim_employee.distance_from_home", "CAST INTEGER", "DQ06"),
 ("NumCompaniesWorked", "hrms", "dim_employee.num_companies_worked", "CAST INTEGER", "DQ06"),
 ("TotalWorkingYears", "hrms", "dim_employee.total_working_years", "CAST INTEGER", "DQ22, DQ23"),
 ("YearsAtCompany", "hrms", "fact.years_at_company; fact.tenure_band_key", "CAST; band join on min/max years", "DQ19-22, DQ25"),
 ("YearsInCurrentRole", "hrms", "fact.years_in_current_role", "CAST INTEGER", "DQ19"),
 ("YearsSinceLastPromotion", "hrms", "fact.years_since_last_promotion", "CAST INTEGER", "DQ20"),
 ("YearsWithCurrManager", "hrms", "fact.years_with_curr_manager", "CAST INTEGER", "DQ21"),
 ("EmployeeCount", "hrms", "not loaded (Bronze only)", "Dropped: constant = 1", "DQ28 profiling"),
 ("Over18", "hrms", "not loaded (Bronze only)", "Dropped: constant = 'Y'", "DQ28 profiling"),
 ("StandardHours", "hrms", "not loaded (Bronze only)", "Dropped: constant = 80", "DQ28 profiling"),
 ("MonthlyIncome", "payroll", "fact.monthly_income; fact.internal_pay_ratio", "CAST; ratio = income / MEDIAN(income) OVER (job_role, job_level)", "DQ16 > 0, DQ27 reconciliation"),
 ("PercentSalaryHike", "payroll", "fact.percent_salary_hike", "CAST INTEGER", "DQ17 0-100"),
 ("StockOptionLevel", "payroll", "fact.stock_option_level", "CAST INTEGER", "DQ14 0-3"),
 ("DailyRate", "payroll", "silver.payroll.daily_rate_undocumented only", "Kept in Silver, excluded from Gold/model: undocumented, does not reconcile with MonthlyIncome", "DQ07"),
 ("HourlyRate", "payroll", "silver.payroll.hourly_rate_undocumented only", "As DailyRate", "DQ07"),
 ("MonthlyRate", "payroll", "silver.payroll.monthly_rate_undocumented only", "As DailyRate", "DQ07"),
 ("PerformanceRating", "performance_reviews", "fact.performance_rating", "CAST; label 1 Low..4 Outstanding (only 3-4 occur)", "DQ13 1-4"),
 ("JobInvolvement", "performance_reviews", "fact.job_involvement", "CAST INTEGER", "DQ13"),
 ("JobSatisfaction", "engagement_survey", "fact.job_satisfaction; fact.satisfaction_index", "CAST; index = mean(job, environment, relationship)", "DQ13"),
 ("EnvironmentSatisfaction", "engagement_survey", "fact.environment_satisfaction; satisfaction_index", "CAST INTEGER", "DQ13"),
 ("RelationshipSatisfaction", "engagement_survey", "fact.relationship_satisfaction; satisfaction_index", "CAST INTEGER", "DQ13"),
 ("WorkLifeBalance", "engagement_survey", "fact.work_life_balance", "CAST INTEGER", "DQ13"),
 ("TrainingTimesLastYear", "training_records", "fact.training_times_last_year", "CAST INTEGER (participation count; no outcome data)", "DQ18 0-52"),
 ("Attrition", "exit_data", "fact.attrition_flag; fact_retention_risk.attrition_flag", "'Yes'->1, 'No'->0", "DQ09, DQ26 reconciliation"),
]


def main():
    raw = pd.read_csv(ROOT / "01_Raw_Datasets/ibm_hr_attrition/emp_attrition.csv", encoding="utf-8-sig", nrows=50)
    assert set(raw.columns) == {m[0] for m in M} and len(M) == 35, "STTM must cover every source column exactly once"
    con = duckdb.connect(str(ROOT / "warehouse/talentiq.duckdb"), read_only=True)
    types = con.execute("SELECT table_name, column_name, data_type FROM duckdb_columns() WHERE schema_name='gold'").df()
    tmap = {(r.table_name, r.column_name): r.data_type for r in types.itertuples()}
    rows = []
    for src, ext, tgt, rule, val in M:
        stype = str(raw[src].dtype).replace("int64", "integer").replace("object", "text").replace("str", "text")
        tgt_types, cur_t = [], None
        import re
        for tok in re.split(r"[;,]|->", tgt):
            tok = tok.strip().split(" ")[0]
            if "." in tok:
                cur_t, c = tok.split(".", 1)
            elif cur_t and tok:
                c = tok
            else:
                continue
            t = {"fact": "fact_workforce_snapshot"}.get(cur_t, cur_t)
            if (t, c) in tmap and f"{t}.{c}: {tmap[(t, c)]}" not in tgt_types:
                tgt_types.append(f"{t}.{c}: {tmap[(t, c)]}")
        rows.append({"Source extract (logical)": f"bronze.{ext}", "Source field": src, "Source type": stype,
                     "Target": tgt, "Target type (verified in warehouse)": "; ".join(tgt_types) or "n/a",
                     "Transformation rule": rule, "Validation (see DQ report)": val, "Provenance": PROV})
    df = pd.DataFrame(rows)
    loaded = df["Target type (verified in warehouse)"] != "n/a"
    out = ROOT / "03_Data_Modelling"
    xl = out / "Source_to_Target_Mapping.xlsx"
    with pd.ExcelWriter(xl) as w:
        df.to_excel(w, sheet_name="STTM", index=False)
        derived = pd.DataFrame([
            ("dim_employee.employee_key", "ROW_NUMBER() OVER (ORDER BY employee_number)", "surrogate key"),
            ("fact.internal_pay_ratio", "monthly_income / MEDIAN(monthly_income) OVER (PARTITION BY job_role, job_level)", "internal equity only, not market"),
            ("fact.satisfaction_index", "(job + environment + relationship satisfaction) / 3", "1-4 scale"),
            ("fact.headcount", "constant 1", "additive count"),
            ("fact_retention_risk.risk_probability", "out-of-fold logistic regression probability (notebook 03)", "retrospective classification"),
            ("fact_retention_risk.risk_band", "High >= 0.30; Medium 0.20-0.30; Low < 0.20", "thresholds from OOF development data")],
            columns=["Derived target", "Rule", "Note"])
        derived.to_excel(w, sheet_name="Derived fields", index=False)
    wb = load_workbook(xl)
    for ws in wb:
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1B2A41")
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(60, max(14, max(len(str(c.value or "")) for c in col) * 0.9))
            for c in col: c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "A2"
    wb.save(xl)
    md = ["# Source-to-Target Mapping (D05)", "", f"Provenance for every row: {PROV}.", "",
          f"Coverage: {len(df)} of 35 source columns mapped; {loaded.sum()} loaded to Gold with types verified against the DuckDB catalogue; "
          f"{(~loaded).sum()} intentionally not loaded (3 constants, 3 undocumented rate fields).", "",
          "fact = gold.fact_workforce_snapshot. Spreadsheet version: `Source_to_Target_Mapping.xlsx`.", "", df.drop(columns=["Provenance"]).to_markdown(index=False),
          "", "## Derived fields", "", derived.to_markdown(index=False)]
    (out / "Source_to_Target_Mapping.md").write_text("\n".join(md), encoding="utf-8")
    print(f"STTM: {len(df)} rows, {loaded.sum()} loaded with verified types, {(~loaded).sum()} not loaded")


if __name__ == "__main__":
    main()
