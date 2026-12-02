# Validation guide: Jessica Thomas

**Assigned components:** Data engineering, SQL, data quality, dimensional model, Power BI Desktop verification.

**Before you start:** Complete `10_Documentation/Windows_Setup_and_Run_Guide.md` steps 1-4 first (virtual environment, install, `python run_all.py`).

## 1. Pipeline and data quality

**Files to inspect:** `02_Data_Engineering/run_pipeline.py`; `04_SQL_Analytics/04_validation.sql`; `10_Documentation/02_Data_Quality_Report.md`

**Commands (PowerShell, repository root, venv active):**
```powershell
python 02_Data_Engineering/run_pipeline.py
```

**Expected results:**
- Ends with '28 checks, 27 PASS, 0 FAIL, 1 INFO'; exit code 0

**Questions you should be able to answer:**
- What does DQ22 check and why?
- How do the negative tests in notebook 01 prove the checks work?

## 2. SQL and star schema

**Files to inspect:** `04_SQL_Analytics/01_ddl.sql`; `03_Data_Modelling/diagrams/03_star_schema.svg`; `10_Documentation/03_Data_Model.md`

**Commands (PowerShell, repository root, venv active):**
```powershell
python tools/run_sql.py "SELECT COUNT(*), COUNT(DISTINCT employee_key) FROM gold.fact_workforce_snapshot"
python tools/run_sql.py --file 04_SQL_Analytics/05_analytics.sql
```

**Expected results:**
- 1470 and 1470 (grain = one row per employee)
- q01 shows headcount 1470, leavers 237, attrition 16.1

**Questions you should be able to answer:**
- Why no date dimension?
- Why is dim_work_pattern a junk dimension?
- What is the grain of demo.fact_training_enrolment?

## 3. Source-to-target mapping

**Files to inspect:** `03_Data_Modelling/Source_to_Target_Mapping.xlsx`

**Commands (PowerShell, repository root, venv active):**
```powershell
(read)
```

**Expected results:**
- 35 source fields; 6 intentionally not loaded (3 constants, 3 undocumented rates)

**Questions you should be able to answer:**
- Pick two fields and trace them Bronze to Gold to DAX.

## 4. Power BI Desktop (mandatory D10)

**Files to inspect:** `07_PowerBI/POWERBI_GUIDE.md`; `07_PowerBI/TalentIQ/TalentIQ.pbip`

**Commands (PowerShell, repository root, venv active):**
```powershell
Open TalentIQ.pbip in Power BI Desktop, Home > Refresh, File > Save as TalentIQ.pbix, File > Export > PDF to 07_PowerBI/exports/TalentIQ_report.pdf
python tools/verify_powerbi_export.py 07_PowerBI/exports/TalentIQ_report.pdf --sales <Sales attrition card> --overtime <Overtime=Yes attrition card>
```

**Expected results:**
- Page 1 cards: 1,470 / 237 / 16.1% / 2.72 / 18.1%; Department = Sales shows 20.6%; Overtime = Yes shows 30.5%; script prints status 'verified'

**Questions you should be able to answer:**
- If a visual errors on open, what do you check first (relationships, data types, DataFolder parameter)?

## Evidence to record

Record in `00_Project_Management/Contribution_Register.xlsx`: in the row for each workstream you checked, set 'Validated by <your name>' to Done (or Issues found) and add the date and evidence (command output saved to `00_Project_Management/evidence/<your-first-name>/`, a screenshot, or a short note). Never mark a row you did not personally check.

## Relevant viva questions

- Walk through Bronze, Silver and Gold.
- How do you know the dashboard numbers are right?
- How would this move to Microsoft Fabric?
- What did the data quality checks find?

Full viva bank: `11_Presentation/Speaker_Script_and_Viva.md`.
