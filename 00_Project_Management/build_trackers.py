"""Build the two trackers from evidence: Mandatory capstone compliance (Project 9) and Portfolio enhancements.
Statuses are set here explicitly and must only say Verified when the verification method has actually been executed."""
import json
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
F = json.loads((ROOT / "08_AI_Insights/facts.json").read_text(encoding="utf-8"))
DQ = pd.read_csv(ROOT / "04_SQL_Analytics/output/dq_results.csv")
TD = pd.read_csv(ROOT / "04_SQL_Analytics/output/q17_training_demo_dq.csv")
PBI = json.loads((ROOT / "07_PowerBI/verification.json").read_text(encoding="utf-8")) if (ROOT / "07_PowerBI/verification.json").exists() else {"status": "not opened"}
pbi_status = "Verified" if PBI.get("status") == "verified" else "Blocked: not opened/refreshed in Power BI Desktop"
V, P = "Verified", "Partially verified"
C = ["ID", "Category", "Requirement (official, Project 9 / p.11)", "Actual implementation", "Artifact location", "Verification method", "Test result", "Status", "Remaining limitation"]
M = [
 ("D01", "Deliverable", "Problem Statement", "Problem, objectives, scope, motivation, philosophy", "10_Documentation/01_Problem_Statement.md", "Reviewed against brief p.9", "Content matches brief wording", V, "Student review pending"),
 ("D02", "Deliverable", "Architecture Diagram", "Implemented local medallion architecture with separate demo and benchmark schemas (DOT source + SVG/PNG)", "03_Data_Modelling/diagrams/01_architecture.*", "Compared with run_pipeline.py and load_benchmarks.py", "Matches implemented system", V, "Fabric: core Bronze-Silver-Gold notebooks ran in a Fabric workspace (5 Dec); risk, benchmark and Power BI layers remain local"),
 ("D03", "Deliverable", "Data Flow Diagram", "Sources, layers, transformations, outputs; synthetic demo and external benchmark flows drawn separately", "03_Data_Modelling/diagrams/02_data_flow.*", "Compared with SQL scripts and benchmark loader", "Matches", V, ""),
 ("D04", "Deliverable", "Data Quality Report", "28 executed checks + 7 synthetic-module checks + 14 external-benchmark checks + negative tests", "10_Documentation/02_Data_Quality_Report.md; 04_SQL_Analytics/output/dq_results.csv", "Executed in run_all.py; pytest", f"{(DQ.status=='PASS').sum()} PASS, {(DQ.status=='FAIL').sum()} FAIL, {(DQ.status=='INFO').sum()} INFO; demo {(TD.failed_records==0).sum()}/{len(TD)}", V, "Source is clean; few real issues to fix"),
 ("D05", "Deliverable", "Source-to-Target Mapping", "35/35 source fields with types, rules, validation, provenance", "03_Data_Modelling/Source_to_Target_Mapping.xlsx", "Coverage + type check vs warehouse catalogue (test)", "35/35 mapped; 29 typed in warehouse", V, ""),
 ("D06", "Deliverable", "Star/Snowflake Schema", "Star: 6 dims, 2 facts, declared grain, FKs", "03_Data_Modelling/diagrams/03_star_schema.*; 04_SQL_Analytics/01_ddl.sql", "DDL executed; RI check DQ24; grain test", "Pass", V, "No date dimension (no dates in source)"),
 ("D07", "Deliverable", "SQL Scripts", "DDL, loads, validation, 20 analytics queries, risk + demo loads, 8 benchmark queries", "04_SQL_Analytics/*.sql", "Executed by run_all.py", "All steps OK", V, ""),
 ("D08", "Deliverable", "Python Notebooks", "4 executed notebooks (engineering, EDA, ML, fairness)", "02_Data_Engineering, 05_EDA, 06_Machine_Learning *.ipynb", "Executed headlessly in run_all.py", "Executed without errors", V, ""),
 ("D09", "Deliverable", "ML Evaluation Report", "Held-out metrics, CIs, calibration, thresholds, risk bands, explainability, fairness investigation", "10_Documentation/04_ML_Evaluation_Report.md", "Numbers generated from ml_metrics.json", f"ROC-AUC {F['test_auc']}, PR-AUC {F['test_prauc']}", V, "Retrospective; age 50+ recall gap"),
 ("D10", "Deliverable", "Power BI Dashboard", "PBIP: 10 tables, 15 relationships, 27 measures, 6 pages, 79 visuals", "07_PowerBI/TalentIQ/TalentIQ.pbip", "Desktop open/refresh/export by Jessica (PR #1, commit 070f9fb); tools/verify_powerbi_export.py re-run independently on the PDF; 12 further figures checked against the warehouse", "Desktop: " + PBI.get("status", "not opened") + "; 11/11 value checks reproduced; slicer checks (Sales 20.6%, Overtime 30.5%) reported by Jessica from Desktop and equal to SQL", pbi_status, "Slicer readings are Jessica's report, not independently observed; cosmetic: raw field names in slicer headers, truncated table columns on pages 4-6" if PBI.get("status") == "verified" else "Needs human open/refresh/export"),
 ("D11", "Deliverable", "Final Presentation (15-20 slides)", "Editable .pptx and PDF, 20 slides, four-act platform storyline", "11_Presentation/TalentIQ_Final_Presentation.pptx/.pdf; Project_Demonstration_Guide.md", "Slide count, OOXML validation, rendered visual QA of all 20 slides, cross-document fact check", "20 slides; validation passed; rendered visual QA; figures match the executive summary and README (final audit 5 Dec); real Power BI exports on slide 16", V if PBI.get("status") == "verified" else P, "Siddhi's perspective is described from her project contributions, not a job title"),
 ("D12", "Deliverable", "Executive Summary (2 pages)", "docx + pdf", "12_Final_Submission/TalentIQ_Executive_Summary.*", "Rendered page count; text-bottom check; cross-document fact check", "Exactly 2 pages (final audit 5 Dec): three data categories, benchmarks, verified status and limits", V, "Limits stated in the summary itself"),
 ("D13", "Deliverable", "Business Recommendations & Future Roadmap", "Evidence-linked actions, roadmap v1.0-v2.0", "10_Documentation/05_Business_Recommendations_and_Roadmap.md", "Each action linked to insight IDs (validator)", "Pass", V, "Actions are hypotheses, not measured effects"),
 ("K1", "KPI", "Attrition Rate", "Leavers / headcount (snapshot)", "SQL q01; DAX Attrition Rate; app", "SQL = Python = Gold CSV reconciliation test", f"{F['attrition_rate']}%", V, "Snapshot proportion, not annual"),
 ("K2", "KPI", "Employee Satisfaction", "Satisfaction index + % job satisfied", "SQL q01; DAX; app", "Reconciliation test", f"{F['satisfaction_index']} / 4", V, ""),
 ("K3", "KPI", "Training Effectiveness", "Observed: not measurable (participation only). Synthetic demo: completion, pass rate, learning gain", "10_Documentation/06_Training_Effectiveness_Demo.md; SQL q18-q20; PBI page 6; app", "7 demo DQ checks; tests", "Demo checks 7/7", P, "Demonstrated on synthetic data only; no observed outcome data"),
 ("K4", "KPI", "Retention Risk", "High-band share (OOF p >= 0.30) + avg risk", "gold.fact_retention_risk; DAX; app", "Risk load validation q14; tests", f"{F['high_pct_workforce']}% High", V, "Retrospective classification"),
 ("ML1", "ML", "Attrition Prediction", "Logistic regression vs dummy/RF/LightGBM", "06_Machine_Learning", "Held-out test; CV", f"ROC-AUC {F['test_auc']}", V, "Single snapshot"),
 ("ML2", "ML", "Retention Risk Scoring", "OOF probabilities + validated bands", "gold.fact_retention_risk", "Band back-test", f"High band observed {F['high_obs']}%", V, ""),
 ("S1", "Source", "HRMS", "Logical extract bronze.hrms", "data/bronze/hrms.parquet", "Row reconciliation DQ01-02", "1,470 rows", V, "Common origin with other extracts"),
 ("S2", "Source", "Payroll", "bronze.payroll", "data/bronze/payroll.parquet", "DQ02, DQ27", "Pass", V, "3 undocumented rate fields excluded"),
 ("S3", "Source", "Performance Reviews", "bronze.performance_reviews (+ engagement survey)", "data/bronze/", "DQ13", "Pass", V, "Ratings only 3-4"),
 ("S4", "Source", "Training Records", "bronze.training_records (participation) + synthetic demo enrolments", "data/bronze/; data/demo/", "DQ18; TD01-07", "Pass", P, "No observed outcomes"),
 ("S5", "Source", "Exit Data", "bronze.exit_data (attrition flag)", "data/bronze/exit_data.parquet", "DQ09, DQ26", "Pass", P, "No exit dates or reasons"),
 ("T1", "Task", "Create employee analytics warehouse", "DuckDB Bronze/Silver/Gold + demo schema", "warehouse/talentiq.duckdb", "run_all + tests", "Pass", V, ""),
 ("T2", "Task", "Analyze workforce trends", "SQL + EDA + app", "04_SQL_Analytics; 05_EDA; app", "Executed", "Pass", V, "No time trends (undated)"),
 ("T3", "Task", "Develop attrition risk model", "See ML1/ML2", "06_Machine_Learning", "Executed", "Pass", V, ""),
 ("T4", "Task", "Build CHRO dashboard", "See D10", "07_PowerBI", "See D10", PBI.get("status", "not opened"), pbi_status, "See D10"),
]
M.append(("TM1", "Administration", "Team composition and registration (now three members)", "team.json; Contribution_Register.xlsx; all artifacts list three members",
          "00_Project_Management/team.json", "Official brief searched for team-size/registration rules", "No rule found in the 11-page brief",
          "Action required: confirm with programme", "Siddhi Mishra perspective recorded from her contributions (5 Dec)"))
RUBRIC = [("R01", "Business Understanding & Problem Definition", 10, "D01, D13", V), ("R02", "Data Acquisition & Engineering", 15, "D02, D03, D07, D08", V),
          ("R03", "Data Quality & Data Preparation", 10, "D04, D05", V), ("R04", "Data Modeling & SQL Analytics", 10, "D06, D07", V),
          ("R05", "Exploratory Data Analysis", 10, "D08", V), ("R06", "Machine Learning Implementation", 15, "D08, D09", V),
          ("R07", "Dashboard & Visualization", 10, "D10 (+ app as complement)", pbi_status), ("R08", "AI-Powered Insights", 5, "08_AI_Insights; assistant", V),
          ("R09", "Documentation & Governance", 5, "09_Governance; 10_Documentation", V), ("R10", "Final Presentation & Business Recommendations", 10, "D11-D13", P)]
for rid, name, w, ev, st in RUBRIC:
    M.append((rid, f"Rubric ({w}%)", name, "Evidence: " + ev, ev, "Linked deliverables verified", "", st, ""))
BON = [("B01", "Microsoft Fabric", "Verified (core): Spark notebooks nb01-nb03 ran in Fabric on 5 Dec; Gold KPIs identical to local; lineage captured", "fabric/; fabric/FABRIC_RUN_LOG.md"),
       ("B02", "Databricks", "Not pursued", ""),
       ("B03", "Real-time Streaming", "Not pursued", ""),
       ("B04", "RAG", "Partial: retrieval stage verified (extractive hybrid BM25 + TF-IDF answers with citations; recall@3 17/20 on unseen questions); live LLM generation not verified", "src/talentiq/rag.py; rag/"),
       ("B05", "Agentic AI", "Partial: tool-using assistant (rule planner, default); LLM tool-calling planner tested live with a free local model on 5 Dec (52/75, weaker, off by default)", "src/talentiq/assistant.py; src/talentiq/llm.py"),
       ("B06", "MLOps", "Partial: model registry + integrity/drift monitor (tested) + monitor workflow (not executed)", "mlops/; 06_Machine_Learning/artifacts/model_registry.json"),
       ("B07", "CI/CD", "Partial: workflows written (Linux + Windows CI, monitor); not executed until repo is pushed", ".github/workflows/"),
       ("B08", "Data Lineage", V, "09_Governance/lineage.md; STTM"), ("B09", "Governance Framework", V, "09_Governance/"),
       ("B10", "AI-powered Decision Support", "Partial: assistant + evidence-linked recommendations (aggregate only)", "app; 08_AI_Insights")]
for bid, name, st, ev in BON:
    M.append((bid, "Bonus", name, st, ev, "", "", st if st in (V,) else st.split(":")[0], ""))
PORT = [
 ("P01", "TalentIQ web app (8 modules)", "app/TalentIQ.py; app/talentiq_ui.py", "AppTest: 8 pages + filter + chat tests", V, "Runs locally; not deployed"),
 ("P02", "AI workforce assistant", "src/talentiq/assistant.py", "Original unseen evaluation: hold-outs 8/15 and 9/13 (first run); post-fix regression: 42/42, 15/15, 13/13 (no longer unseen); search_docs routing added 4 Dec with no regressions", V, "Rule planner; LLM planner governed but not run live"),
 ("P03", "Real app screenshots", "13_Portfolio/screenshots/app/", "Recaptured 4 Dec from the integrated app (headless Chrome), incl. benchmark panel and cited answer", V, ""),
 ("P04", "Power BI screenshots", "07_PowerBI/exports/", "6 page exports from Power BI Desktop (Jessica, 4 Dec)", "Verified" if PBI.get("status") == "verified" else "Blocked", "Used in deck slide 16"),
 ("P05", "CI workflow", ".github/workflows/ci.yml", "Green on ubuntu-latest and windows-latest for every push; pip-audit step (no known vulnerabilities)", V, ""),
 ("P06", "Model registry / versioning", "06_Machine_Learning/artifacts/model_registry.json", "Generated in run_all", V, ""),
 ("P07", "Unit/integration/negative tests", "tests/", "pytest", V, ""),
 ("P08", "README, case studies, LinkedIn, CV bullets, interview prep, demo storyboard", "13_Portfolio/", "Claims checked against evidence", "In progress", "Publication requires approval"),
 ("P09", "Microsoft Fabric version", "fabric/; fabric/FABRIC_RUN_LOG.md", "5 Dec: nb01-nb03 ran in Fabric (trial, no purchase): Bronze hash verified, Silver 5/5, Gold 1470/237/16.12/2.721 identical to local; lineage captured", "Verified", "Core Bronze-Silver-Gold only; SQL-endpoint query, risk/demo/benchmark tables and Power BI on Fabric not done"),
 ("P11", "Document retrieval (extractive; RAG retrieval stage)", "src/talentiq/rag.py; rag/unseen_eval.py", "Hybrid BM25 + TF-IDF (Siddhi, PR #2): recall@3 19/20 dev, 17/20 (0.85) on unseen questions; cited answers via search_docs", V, "Extractive answers; LLM synthesis not run live"),
 ("P12", "LLM framework", "src/talentiq/llm.py; assistant.LLMPlanner; tools/ollama_eval.py", "Live evaluation 5 Dec with Ollama qwen2.5:3b on a laptop: 52/75, tool 41/57, exact number 8/22, 8 withheld by numeric guard, refusals 18/18 (input guard); both LLM paths share budget and identifier guard", "Verified (evaluated)", "Weaker than the rule planner, so off by default; paid API not approved; not tuned to the questions"),
 ("P13", "MLOps monitor", "mlops/monitor.py; mlops/monitor_config.json", "Configurable thresholds and alert summary (Siddhi); integrity OK; injected drift detected (test)", V, "Scheduled workflow exists; no real new batches yet"),
 ("P14", "Deployment configs and review", "Dockerfile; deploy/STREAMLIT_CLOUD.md; deploy/DEPLOYMENT_REVIEW.md", "Deployed 5 Dec with approval: https://talentiq-capstone.streamlit.app (free tier, no secrets); 8/8 pages and assistant checks verified live", "Verified", "Free apps sleep when idle; Docker image not built"),
 ("P15", "GitHub repository", "github.com/ShamScripts/TalentIQ (public, history sanitized)", "GitHub Actions CI on ubuntu-latest and windows-latest: see STATUS.md", "Verified", "v1.1.0 tag pushed from a team laptop (workspace proxy refuses tags)"),
 ("P16", "External benchmarks (UCI Absenteeism, BLS JOLTS)", "src/talentiq/benchmarks.py; 04_SQL_Analytics/08_benchmarks_uci.sql, 09_benchmarks_jolts.sql; 10_Documentation/12_External_Benchmarks.md; DATA_SOURCES.md", "Licences verified on official pages (UCI CC BY 4.0; BLS public domain, cite BLS). UCI 740 rows reconciled; JOLTS 7 series, 994 rows, spot-checked to raw. 12 blocking checks 0 failures, 2 informational. Separation enforced by checks and tests; IBM model unchanged", "Verified", "Context only: never joined to IBM employees, never a model feature. J7/J8 (Jessica) and S7 (Siddhi) optional"),
 ("P10", "Public portfolio release", "README.md; DATA_SOURCES.md", "Personal data, IDs, local paths and programme brief removed from all history", "Partially verified", "Code licence to be chosen by the three authors"),
]
def _ok(path):
    return (ROOT / path).exists()
S0 = _ok("00_Project_Management/evidence/siddhi/windows_build.txt") or _ok("00_Project_Management/evidence/windows_laptop/windows_laptop_build.txt")
READY = [
 ("G01", "Core implementation frozen", "All", "CONTRIBUTING.md (Core freeze)", "Freeze rules published; bug fixes only via reviewed PR", V),
 ("G02", "CI green on Ubuntu and Windows (main)", "Shambhavi", "GitHub Actions", "Checked after every push; see STATUS.md", V),
 ("G03", "Public repo sanitized; no secrets or personal data", "Shambhavi", "STATUS.md; tests/test_infra.py", "History rewritten and scanned; privacy and secret checks in CI", V),
 ("G04", "Data licences and attribution", "Shambhavi", "DATA_SOURCES.md", "IBM ODbL/DbCL, UCI CC BY 4.0, BLS public domain verified at source", V),
 ("G05", "External benchmarks integrated, independent of IBM data and model", "Shambhavi", "10_Documentation/12_External_Benchmarks.md", "14 checks; separation tests", V),
 ("G06", "Power BI verified in Desktop (D10, mandatory)", "Jessica", "07_PowerBI/verification.json", "Status 'verified' written by tools/verify_powerbi_export.py", pbi_status if PBI.get("status") == "verified" else "Open"),
 ("G07", "Deck and executive summary regenerated with real Power BI screenshots (D11, D12)", "Shambhavi", "11_Presentation; 12_Final_Submission", "Regenerated after D10; validated; 2-page check", V if PBI.get("status") == "verified" else "Open"),
 ("G08", "Submission package builds with no NOT READY line", "Shambhavi", "tools/build_submission.py", "Run after G06-G07", V if (ROOT / "12_Final_Submission/TalentIQ_Submission/submission_manifest.csv").exists() and pd.read_csv(ROOT / "12_Final_Submission/TalentIQ_Submission/submission_manifest.csv").Status.astype(str).str.startswith("Verified").all() else "Open"),
 ("G09", "Independent Windows build evidence (S0)", "Shambhavi (run on her laptop, 5 Dec)", "00_Project_Management/evidence/windows_laptop/windows_laptop_build.txt; evidence/windows_ci/ (CI)", "ALL STEPS OK on a Windows laptop from a fresh clone", V if S0 else "Partially verified: Windows CI only"),
 ("G10", "Three-member registration confirmed with the programme", "Shambhavi", "Email or confirmation", "Programme coordinators", "Open"),
 ("G11", "Contribution register records implementation ownership", "All", "00_Project_Management/Contribution_Register.xlsx", "Every workstream has an owner, date and evidence; no unrecorded work claimed", "Verified"),
 ("G12", "Presentation rehearsal", "All", "11_Presentation/Project_Demonstration_Guide.md", "Timed run-through", "Open"),
 ("G13", "Submitted commit tagged (v1.2.0) from a laptop", "Shambhavi", "GitHub tags", "Tag CI green", "Open"),
 ("G14", "Code licence chosen (not required for submission)", "All", "13_Portfolio/Licensing_Options.md", "LICENSE file added", "Open"),
]
out = ROOT / "00_Project_Management/TalentIQ_Compliance_Tracker.xlsx"
with pd.ExcelWriter(out) as w:
    pd.DataFrame(M, columns=C).to_excel(w, sheet_name="Mandatory_Compliance", index=False)
    pd.DataFrame(PORT, columns=["ID", "Enhancement", "Artifact", "Verification / test result", "Status", "Limitation"]).to_excel(w, sheet_name="Portfolio_Enhancements", index=False)
    pd.DataFrame(READY, columns=["ID", "Submission gate", "Owner", "Evidence", "How it is checked", "Status"]).to_excel(w, sheet_name="Submission_Readiness", index=False)
wb = load_workbook(out)
fills = {"Verified": "D7F0EC", "Partially verified": "FFF2CC", "Blocked": "F8D7DA"}
for ws in wb:
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="14324F")
    st_col = [c.value for c in ws[1]].index("Status") + 1
    for row in ws.iter_rows(min_row=2):
        v = str(row[st_col - 1].value or "")
        for k, col in fills.items():
            if v.startswith(k):
                row[st_col - 1].fill = PatternFill("solid", fgColor=col)
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = 16 if col[0].column_letter == "A" else 34
        for c in col: c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "B2"
wb.save(out)
mand = pd.DataFrame(M, columns=C); d = mand[mand.ID.str.startswith("D")]
print(f"deliverables verified {int((d.Status == V).sum())}/13 | status counts:", mand.Status.value_counts().to_dict())
