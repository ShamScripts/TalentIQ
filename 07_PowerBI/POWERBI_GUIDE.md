# Power BI: open, verify and (fallback) rebuild

> **Status (4 Dec 2026): verified in Power BI Desktop by Jessica Thomas** (PR #1, commit `070f9fb`; `verification.json`, exports in `exports/`).
> The project files in `TalentIQ/` were re-saved by Power BI Desktop and are now the source of truth: `TalentIQ/TalentIQ.pbip` is canonical; `TalentIQ/TalentIQ_verified.pbip` is the same model re-saved under another name (checked 5 Dec: identical visuals, pages, theme and semantic model; only report metadata such as schema version and active page differ). Both stay in the repository as Jessica saved them; the submission package ships only the canonical `TalentIQ.pbip`.
>
> **Data path (portability):** the model reads Gold files through one parameter, `DataFolder`, defaulting to `C:\TalentIQ\data\gold\`. Either clone the repository to `C:\TalentIQ` and run `python run_all.py`, or open the project and set *Transform data > Edit parameters > DataFolder* to your clone's `data\gold\` folder (with the trailing backslash), then Refresh. No other path is hard-coded.
> **Do not re-run `build_pbip.py`** unless you intend to discard the Desktop-saved files: it rewrites `TalentIQ/` in the generator's older format and removes `TalentIQ_verified`.
> A third copy (`TalentIQ.pbix.*`) in Jessica's commit had corrupted files (zero bytes) and was removed from `main` during integration; it remains in the history of commit `070f9fb`.

## Option A (primary): open the generated project
1. Requires Power BI Desktop (a recent version that opens PBIP with the PBIR report format; enable *File > Options > Preview features > Power BI Project (.pbip) save option* and *Store reports using enhanced metadata format (PBIR)* if prompted).
2. Regenerate the project with your local path to the Gold CSVs (note the trailing backslash):
   `python 07_PowerBI/build_pbip.py "<your clone>\\data\\gold\\"`
3. Open `07_PowerBI/TalentIQ/TalentIQ.pbip`, then **Refresh**. If the path is wrong: *Transform data > Edit parameters > DataFolder*.
4. Verify against SQL (then run `python tools/verify_powerbi_export.py 07_PowerBI/exports/TalentIQ_report.pdf --sales <value> --overtime <value>`) (`04_SQL_Analytics/output/q01_headline_kpis.csv`): Headcount 1,470; Leavers 237; Attrition Rate 16.1%; Avg Satisfaction Index 2.72; High Risk % 18.1%.
5. Test slicers: Department = Sales should show attrition 20.6% (SQL q02). Overtime = Yes should show 30.5%.
6. *File > Save as* `TalentIQ.pbix` too, and export each page to PDF/PNG for the deck (slide 15) and portfolio.

## Option B (fallback): build by hand from the same assets
1. *Get data > Text/CSV* for each of the 10 files in `data/gold/` (8 observed tables plus `demo_dim_training_programme.csv` and `demo_fact_training_enrolment.csv`, SYNTHETIC). Check types (keys whole number; `risk_probability`, `internal_pay_ratio`, `satisfaction_index` decimal).
2. Create the relationships (Model view):

| From (many) | To (one) | Cardinality |
|---|---|---|
| fact_workforce_snapshot[employee_key] | dim_employee[employee_key] | Many-to-one, single direction |
| fact_workforce_snapshot[department_key] | dim_department[department_key] | Many-to-one, single direction |
| fact_workforce_snapshot[job_role_key] | dim_job_role[job_role_key] | Many-to-one, single direction |
| fact_workforce_snapshot[job_level_key] | dim_job_level[job_level_key] | Many-to-one, single direction |
| fact_workforce_snapshot[tenure_band_key] | dim_tenure_band[tenure_band_key] | Many-to-one, single direction |
| fact_workforce_snapshot[work_pattern_key] | dim_work_pattern[work_pattern_key] | Many-to-one, single direction |
| fact_retention_risk[employee_key] | dim_employee[employee_key] | Many-to-one, single direction |
| fact_retention_risk[department_key] | dim_department[department_key] | Many-to-one, single direction |
| fact_retention_risk[job_role_key] | dim_job_role[job_role_key] | Many-to-one, single direction |
| fact_retention_risk[job_level_key] | dim_job_level[job_level_key] | Many-to-one, single direction |
| fact_retention_risk[tenure_band_key] | dim_tenure_band[tenure_band_key] | Many-to-one, single direction |
| fact_retention_risk[work_pattern_key] | dim_work_pattern[work_pattern_key] | Many-to-one, single direction |
| demo_fact_training_enrolment[employee_key] | dim_employee[employee_key] | Many-to-one, single direction |
| demo_fact_training_enrolment[department_key] | dim_department[department_key] | Many-to-one, single direction |
| demo_fact_training_enrolment[programme_key] | demo_dim_training_programme[programme_key] | Many-to-one, single direction |

3. Hide key columns; set `tenure_band` sort-by `tenure_band_key` and `risk_band` sort-by `risk_band_order`.
4. Create the measures from `TalentIQ_Measures.dax` (Table and format noted for each).
5. *View > Themes > Browse for themes*: `TalentIQ_Theme.json`.
6. Build the six pages listed in `build_pbip.py` (`build_report`): Executive Workforce Overview, Attrition Intelligence, Compensation & Career Growth, Employee Experience & Development, Predictive Retention Intelligence, Training Effectiveness (Synthetic Demo); add slicers for department, level band, overtime, tenure band on each page.
7. Optional drill-through: on a "Department detail" page, add `dim_department[department_name]` to Drill-through fields.

## Verification status
Recorded in `00_Project_Management/STATUS.md`. The report JSON is schema-validated in the build environment; the semantic model and visuals count as verified only after they open and refresh in Power BI Desktop and the KPI checks above match.
