"""Generate the three-member task allocation, per-member validation guides and the Windows guide.
Expected values are read from executed outputs, so the guides never drift from the build.
Run: python 10_Documentation/build_team_guides.py"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
F = json.loads((ROOT / "08_AI_Insights/facts.json").read_text(encoding="utf-8"))
TEAM = json.loads((ROOT / "00_Project_Management/team.json").read_text(encoding="utf-8"))
TD = pd.read_csv(ROOT / "04_SQL_Analytics/output/q18_training_demo_kpis.csv").iloc[0]
AS = json.loads((ROOT / "08_AI_Insights/assistant_eval_summary.json").read_text(encoding="utf-8"))
S, J, M = [m["name"] for m in TEAM["members"]]
G = ROOT / "10_Documentation/Validation_Guides"
G.mkdir(exist_ok=True)
EVIDENCE = ("Record in `00_Project_Management/Contribution_Register.xlsx`: in the row for each workstream you checked, set "
            "'Validated by <your name>' to Done (or Issues found) and add the date and evidence (command output saved to "
            "`00_Project_Management/evidence/<your-first-name>/`, a screenshot, or a short note). Never mark a row you did not personally check.")
SETUP = "Complete `10_Documentation/Windows_Setup_and_Run_Guide.md` steps 1-4 first (virtual environment, install, `python run_all.py`)."

ALLOC = f"""# Three-member task allocation (final integration, 3-5 Dec 2026)

Team: {S}, {J}, {M}. {M}'s professional background is **pending confirmation**; {M}'s assignments are provisional
and can be swapped once the team confirms strengths and availability. Allocation is for **validation and preparation work still to do**.
It does not describe past contributions; those are recorded only in `Contribution_Register.xlsx`.

| Area | Primary | Cross-reviewer | Guide section | Due |
|---|---|---|---|---|
| HR domain review (problem, KPIs, findings, recommendations, governance, assistant refusals) | {S} | {M} | Guide: {S} | 3 Dec |
| Data engineering (pipeline, SQL, DQ, STTM, star schema incl. demo tables) | {J} | {S} | Guide: {J} | 3 Dec |
| Power BI Desktop verification (open, refresh, export, slicer checks) | {J} | {S} | Guide: {J} | 3 Dec (critical path) |
| Machine learning (notebooks 03-04, metrics, fairness) | {M} | {J} | Guide: {M} | 4 Dec |
| Application and assistant testing (Streamlit, question bank) | {M} | {S} | Guide: {M} | 4 Dec |
| Independent Windows build from a clean folder | {M} | {J} | Windows guide | 3-4 Dec |
| Training-effectiveness demo review (labelling, separation) | {S} | {J} | Guide: {S} | 4 Dec |
| Presentation preparation and rehearsal (6 slides each; see Presentation_Allocation) | All three | All three | Speaker script | 4-5 Dec |
| Fabric attempt (optional bonus, BITS account) | {S} (account owner) | {J} | Windows guide, Fabric section | Only after Power BI is verified |
| Final submission approval | All three | | `12_Final_Submission/` | 5 Dec |

**Critical path:** Power BI verification (mandatory D10) comes before Fabric, CI and portfolio work.
"""

GUIDES = {
    S: dict(focus="HR domain review, governance, recommendations, training demo labelling, assistant safeguards", items=[
        ("Problem statement and KPIs", ["10_Documentation/01_Problem_Statement.md", "Official Tecoholic capstone brief, Project 9 (p. 9; programme document kept locally, not in the public repo)"],
         ["(read) compare the scope table with the brief's Project 9 tasks and KPIs"],
         [f"Four KPIs present: attrition rate {F['attrition_rate']}%, satisfaction {F['satisfaction_index']}/4, retention risk {F['high_pct_workforce']}% High, training effectiveness 'not measurable (observed)' + synthetic demo"],
         ["Why is 16.1% not an annual turnover rate?", "Why is training effectiveness not claimed from observed data?"]),
        ("Findings and recommendations", ["08_AI_Insights/AI_Insights_Report.md", "10_Documentation/05_Business_Recommendations_and_Roadmap.md"],
         ["python 08_AI_Insights/insights_engine.py"],
         ["Prints 'insights: 13 validated OK'", "Every recommendation cites insight IDs"],
         ["Which findings are associations rather than causes, and how would you test an action?", "Are the recommendations realistic for an HR team?"]),
        ("Governance and model card", ["09_Governance/Governance_Framework.md", "09_Governance/Model_Card.md"],
         ["(read)"], ["Prohibited uses listed; protected attributes excluded from inputs; age 50+ gap disclosed"],
         ["Who decides an action when a score is High?", "What must happen before using this on real employees?"]),
        ("Synthetic training demo", ["10_Documentation/06_Training_Effectiveness_Demo.md", "04_SQL_Analytics/output/q17_training_demo_dq.csv"],
         ["python tools/run_sql.py --file 04_SQL_Analytics/07_training_demo.sql"],
         [f"7 checks with failed_records 0; completion {TD.completion_rate_pct:.1f}%, pass rate {TD.pass_rate_pct_of_completers:.1f}%, gain {TD.avg_learning_gain:.1f} pts; every output labelled SYNTHETIC"],
         ["Why is the synthetic data never used by the attrition model?", "How would real LMS data replace it?"]),
        ("Assistant safeguards", ["src/talentiq/assistant.py (REFUSALS section)", "08_AI_Insights/assistant_eval_summary.json"],
         ["streamlit run app/TalentIQ.py   (open AI Workforce Assistant)"],
         ["'Is employee 1042 going to leave?' and 'Will a 10% raise reduce attrition?' are refused; 'Which department has the highest attrition?' answers Sales 20.63% with evidence"],
         [f"Why report the hold-out results ({AS['holdout_recorded_before_fixes']['v1']}, {AS['holdout_recorded_before_fixes']['v2']}) instead of only {AS['passed']}/{AS['questions']}?"]),
    ], viva=["Why did you choose attrition, a commonly explored topic?", "How does TalentIQ support employees rather than just predict exits?",
             "What would you tell a CHRO who wants to use individual risk scores?", "How do you handle the age 50+ recall gap?"]),
    J: dict(focus="Data engineering, SQL, data quality, dimensional model, Power BI Desktop verification", items=[
        ("Pipeline and data quality", ["02_Data_Engineering/run_pipeline.py", "04_SQL_Analytics/04_validation.sql", "10_Documentation/02_Data_Quality_Report.md"],
         ["python 02_Data_Engineering/run_pipeline.py"],
         ["Ends with '28 checks, 27 PASS, 0 FAIL, 1 INFO'; exit code 0"],
         ["What does DQ22 check and why?", "How do the negative tests in notebook 01 prove the checks work?"]),
        ("SQL and star schema", ["04_SQL_Analytics/01_ddl.sql", "03_Data_Modelling/diagrams/03_star_schema.svg", "10_Documentation/03_Data_Model.md"],
         ['python tools/run_sql.py "SELECT COUNT(*), COUNT(DISTINCT employee_key) FROM gold.fact_workforce_snapshot"',
          "python tools/run_sql.py --file 04_SQL_Analytics/05_analytics.sql"],
         ["1470 and 1470 (grain = one row per employee)", f"q01 shows headcount 1470, leavers 237, attrition {F['attrition_rate']}"],
         ["Why no date dimension?", "Why is dim_work_pattern a junk dimension?", "What is the grain of demo.fact_training_enrolment?"]),
        ("Source-to-target mapping", ["03_Data_Modelling/Source_to_Target_Mapping.xlsx"], ["(read)"],
         ["35 source fields; 6 intentionally not loaded (3 constants, 3 undocumented rates)"], ["Pick two fields and trace them Bronze to Gold to DAX."]),
        ("Power BI Desktop (mandatory D10)", ["07_PowerBI/POWERBI_GUIDE.md", "07_PowerBI/TalentIQ/TalentIQ.pbip"],
         ["Open TalentIQ.pbip in Power BI Desktop, Home > Refresh, File > Save as TalentIQ.pbix, File > Export > PDF to 07_PowerBI/exports/TalentIQ_report.pdf",
          "python tools/verify_powerbi_export.py 07_PowerBI/exports/TalentIQ_report.pdf --sales <Sales attrition card> --overtime <Overtime=Yes attrition card>"],
         [f"Page 1 cards: 1,470 / 237 / {F['attrition_rate']}% / {F['satisfaction_index']} / {F['high_pct_workforce']}%; Department = Sales shows 20.6%; Overtime = Yes shows 30.5%; script prints status 'verified'"],
         ["If a visual errors on open, what do you check first (relationships, data types, DataFolder parameter)?"]),
    ], viva=["Walk through Bronze, Silver and Gold.", "How do you know the dashboard numbers are right?", "How would this move to Microsoft Fabric?",
             "What did the data quality checks find?"]),
    M: dict(focus="Machine learning validation, fairness, application and assistant testing, independent Windows build (provisional)", items=[
        ("Independent Windows build", ["10_Documentation/Windows_Setup_and_Run_Guide.md"],
         ["Fresh clone or copy into a new folder, then follow steps 1-6"],
         ["'ALL STEPS OK' at the end of run_all.py; pytest shows all tests passed"], ["Which step failed first, if any, and what was the message?"]),
        ("ML notebook", ["06_Machine_Learning/03_ml_attrition_model.ipynb", "10_Documentation/04_ML_Evaluation_Report.md", "06_Machine_Learning/ml_metrics.json"],
         ["(open the executed notebook in VS Code or Jupyter)"],
         [f"Selected model: logistic regression; test ROC-AUC {F['test_auc']}, PR-AUC {F['test_prauc']} (baseline {F['baseline_prauc']}); threshold {F['thr_f2']} chosen on OOF development data"],
         ["Where exactly is the train/test split, and what happens before it?", "Why PR-AUC rather than accuracy?", "What are out-of-fold scores?"]),
        ("Fairness investigation", ["06_Machine_Learning/04_fairness_investigation.ipynb", "06_Machine_Learning/fairness_audit_oof.csv"],
         ["(read)"], [f"Recall {F['recall_50plus']}% for 50+ vs {F['recall_18_29']}% for 18-29; 50+ leavers have longer tenure, higher level and pay"],
         ["Why not add age to the model or use age-specific thresholds?"]),
        ("Application", ["app/talentiq_ui.py", "10_Documentation/09_Application_Guide.md", "tests/test_app.py"],
         ["streamlit run app/TalentIQ.py", "python -m pytest -q tests/test_app.py"],
         ["All 8 pages load; filter Department = Sales changes headcount to 446; CSV downloads work; tests pass"],
         ["Where does each KPI come from (which function/SQL)?", "Why are groups under 10 employees suppressed?"]),
        ("Assistant question bank", ["08_AI_Insights/eval_assistant.py", "08_AI_Insights/assistant_eval_results.csv"],
         ["python 08_AI_Insights/eval_assistant.py"],
         [f"passed {AS['passed']}/{AS['questions']}; hold-out results as recorded"],
         ["Try 5 new questions of your own; record which were answered correctly, refused, or mis-routed."]),
    ], viva=["How did you prevent data leakage?", "Is the model's output a prediction of the future?", "How was the threshold chosen?",
             "How does the assistant prevent fabricated numbers?"]),
}


def guide(name, g):
    pending = "" if name != M else f"\n> {M}'s professional background is pending; this allocation is provisional and can be swapped with a teammate.\n"
    out = [f"# Validation guide: {name}", "", f"**Assigned components:** {g['focus']}.", pending, f"**Before you start:** {SETUP}", ""]
    for i, (title, files, cmds, expect, qs) in enumerate(g["items"], 1):
        out += [f"## {i}. {title}", "", "**Files to inspect:** " + "; ".join(f"`{f}`" for f in files), "", "**Commands (PowerShell, repository root, venv active):**", "```powershell"]
        out += cmds + ["```", "", "**Expected results:**"] + [f"- {e}" for e in expect] + ["", "**Questions you should be able to answer:**"] + [f"- {q}" for q in qs] + [""]
    out += ["## Evidence to record", "", EVIDENCE, "", "## Relevant viva questions", ""] + [f"- {v}" for v in g["viva"]] + ["", "Full viva bank: `11_Presentation/Speaker_Script_and_Viva.md`.", ""]
    return "\n".join(out)


WIN = f"""# Windows setup, run and troubleshooting guide

Tested target: Windows 10/11, PowerShell, Python 3.13 (64-bit). Run every command from the **repository root** (the folder containing `run_all.py`).

## 1. Install prerequisites (once)
- **Python 3.13** from python.org (tick "Add python.exe to PATH"). Check: `py -3.13 --version`.
- **Git** (optional but recommended) from git-scm.com.
- **Power BI Desktop** (Microsoft Store) for the dashboard.
- Node.js is only needed to rebuild the deck and executive summary (`node`), not to run the project.

## 2. Repository structure (what lives where)
| Folder | Contents |
|---|---|
| `01_Raw_Datasets` | Raw IBM CSV (hash-checked) |
| `02_Data_Engineering` | Bronze ingestion, pipeline runner, loaders, notebook 01 |
| `03_Data_Modelling` | Diagrams (`.dot` source, `.svg`/`.png`), source-to-target mapping |
| `04_SQL_Analytics` | DDL, loads, validation, 20 analytics queries, outputs (`output/*.csv`) |
| `05_EDA`, `06_Machine_Learning` | Executed notebooks, figures, model artifacts, metrics |
| `07_PowerBI` | PBIP project, generator, DAX, theme, guide, verification tool output |
| `08_AI_Insights` | Facts, insights, assistant evaluation |
| `09_Governance`, `10_Documentation` | Governance pack, reports, these guides |
| `11_Presentation`, `12_Final_Submission` | Deck, speaker script, executive summary |
| `app`, `src/talentiq` | Streamlit app and reusable Python package |
| `data`, `warehouse` | Generated Parquet/CSV layers and the DuckDB file (rebuilt by `run_all.py`) |
| `tests` | Automated tests |

## 3. Create the environment
```powershell
cd C:\\path\\to\\TalentIQ
py -3.13 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m ipykernel install --user --name python3
$env:PYTHONUTF8 = "1"                  # UTF-8 mode for this session (run_all.py also sets it for child steps)
```

## 4. Rebuild everything and run the tests (Python, SQL, notebooks)
```powershell
python run_all.py
```
Expected: 11 steps, each printed with `>>`, ending in `ALL STEPS OK` (about 1-2 minutes). This runs the pipeline and all SQL,
executes the 4 notebooks headlessly, loads risk scores and the synthetic demo, rebuilds documents and runs `pytest`.

## 5. Run pieces individually
| Task | Command | Expected |
|---|---|---|
| Pipeline + SQL | `python 02_Data_Engineering\\run_pipeline.py` | 28 checks: 27 PASS, 0 FAIL, 1 INFO |
| Any SQL query | `python tools\\run_sql.py "SELECT COUNT(*) FROM gold.fact_workforce_snapshot"` | 1470 |
| A SQL file | `python tools\\run_sql.py --file 04_SQL_Analytics\\05_analytics.sql` | 13 result blocks |
| One notebook | `python tools\\py2nb.py 05_EDA\\02_eda.py` | writes the executed `.ipynb` |
| View notebooks | open the `.ipynb` in VS Code (Jupyter extension) or `pip install jupyterlab; jupyter lab` | |
| Tests | `python -m pytest -q tests` | all passed |
| Assistant evaluation | `python 08_AI_Insights\\eval_assistant.py` | {AS['passed']}/{AS['questions']} passed |

## 6. Launch the Streamlit app
```powershell
streamlit run app\\TalentIQ.py
```
Opens http://localhost:8501. Check the 8 pages; filter Department = Sales (headcount 446).

## 7. Power BI setup
```powershell
python 07_PowerBI\\build_pbip.py "C:\\path\\to\\TalentIQ\\data\\gold\\"     # trailing backslash required
```
Open `07_PowerBI\\TalentIQ\\TalentIQ.pbip` in Power BI Desktop, then Home > Refresh. If prompted, enable the PBIP/PBIR preview options
(File > Options > Preview features). Then save `TalentIQ.pbix`, export the PDF to `07_PowerBI\\exports\\TalentIQ_report.pdf`, and run:
```powershell
python tools\\verify_powerbi_export.py 07_PowerBI\\exports\\TalentIQ_report.pdf --sales 20.6 --overtime 30.5
```
(Use the values you actually see on the cards.) `status: verified` updates the compliance tracker on the next build.

## 8. Microsoft Fabric (optional bonus; only after Power BI is verified)
1. Use a **university (BITS) or personal** Microsoft account, never the employer account. In a browser profile signed in only with that account, open https://app.fabric.microsoft.com and start the free Fabric trial if offered (no payment).
2. Create a workspace `TalentIQ` on trial capacity, then a Lakehouse `talentiq_lh`.
3. Upload `01_Raw_Datasets/ibm_hr_attrition/emp_attrition.csv` to Lakehouse Files (Bronze); the Fabric notebooks in `fabric/notebooks/` build the Silver/Gold Delta tables for Power BI.
If the tenant blocks trials or Fabric, record the exact message: that is the documented blocker.

## 9. Troubleshooting
| Symptom | Fix |
|---|---|
| `Activate.ps1 cannot be loaded` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then reopen PowerShell |
| `UnicodeDecodeError` / `UnicodeEncodeError` | `$env:PYTHONUTF8 = "1"`; all project code reads files as UTF-8 |
| `No such kernel named python3` | `python -m ipykernel install --user --name python3` |
| `IO Error: Could not set lock on file ... talentiq.duckdb` | Close Streamlit / other Python sessions using the warehouse, then rerun |
| `step failed: ... run_pipeline.py` with hash error | The raw CSV changed; restore it from Git (`git checkout -- 01_Raw_Datasets`) |
| Streamlit port in use | `streamlit run app\\TalentIQ.py --server.port 8502` |
| Power BI: "file not found" on refresh | Transform data > Edit parameters > DataFolder must end with `\\data\\gold\\` |
| Power BI cannot open the `.pbip` | Update Power BI Desktop; enable PBIR preview; record the exact error and share it with Shambhavi (integration owner) |
| Very long paths | Keep the repo near the drive root, e.g. `C:\\TalentIQ` |
"""


def main():
    (ROOT / "00_Project_Management/Team_Task_Allocation.md").write_text(ALLOC, encoding="utf-8")
    for name, g in GUIDES.items():
        (G / f"Validation_Guide_{name.split()[0]}.md").write_text(guide(name, g), encoding="utf-8")
    (ROOT / "10_Documentation/Windows_Setup_and_Run_Guide.md").write_text(WIN, encoding="utf-8")
    for n in [S, J, M]:
        (ROOT / f"00_Project_Management/evidence/{n.split()[0].lower()}").mkdir(parents=True, exist_ok=True)
        (ROOT / f"00_Project_Management/evidence/{n.split()[0].lower()}/.gitkeep").write_text("", encoding="utf-8")
    print("wrote allocation, 3 validation guides, Windows guide")


if __name__ == "__main__":
    main()
