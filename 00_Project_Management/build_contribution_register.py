"""Contribution register: who built and who validated each workstream. Only record what actually happened.
Validation cells stay 'Pending' until the named member has reviewed the artifact and recorded the date and evidence."""
import json
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
TEAM = json.loads((ROOT / "00_Project_Management/team.json").read_text(encoding="utf-8"))
NAMES = [m["name"] for m in TEAM["members"]]
AI = "Shambhavi Jha (AI-assisted)"
WS = [
    ("W01", "Problem definition, scope, KPIs", "10_Documentation/01_Problem_Statement.md"),
    ("W02", "Dataset selection, licence, provenance", "09_Governance/Data_Licence_and_Provenance.md"),
    ("W03", "Bronze ingestion and pipeline", "02_Data_Engineering/"),
    ("W04", "Silver/Gold SQL, star schema, DDL", "04_SQL_Analytics/01-03*.sql; 03_Data_Modelling/"),
    ("W05", "Data quality checks and report", "04_SQL_Analytics/04_validation.sql; 10_Documentation/02_Data_Quality_Report.md"),
    ("W06", "Source-to-target mapping", "03_Data_Modelling/Source_to_Target_Mapping.xlsx"),
    ("W07", "Architecture and data-flow diagrams", "03_Data_Modelling/diagrams/"),
    ("W08", "SQL analytics queries", "04_SQL_Analytics/05_analytics.sql"),
    ("W09", "EDA notebook", "05_EDA/02_eda.ipynb"),
    ("W10", "ML model, evaluation, risk scoring", "06_Machine_Learning/03_ml_attrition_model.ipynb; 10_Documentation/04_ML_Evaluation_Report.md"),
    ("W11", "Fairness audit and age 50+ investigation", "06_Machine_Learning/04_fairness_investigation.ipynb"),
    ("W12", "Power BI semantic model and report (PBIP)", "07_PowerBI/"),
    ("W13", "Power BI Desktop open, refresh, export, KPI reconciliation", "07_PowerBI/verification.json"),
    ("W14", "Synthetic training-effectiveness module", "src/talentiq/training_demo.py; 10_Documentation/06_Training_Effectiveness_Demo.md"),
    ("W15", "Grounded insights and AI assistant", "08_AI_Insights/; src/talentiq/assistant.py"),
    ("W16", "Streamlit web application", "app/"),
    ("W17", "Governance framework and model card", "09_Governance/"),
    ("W18", "Tests, CI, reproducibility", "tests/; .github/workflows/ci.yml; run_all.py"),
    ("W19", "Presentation and speaker notes", "11_Presentation/"),
    ("W20", "Executive summary", "12_Final_Submission/"),
    ("W21", "Recommendations and roadmap", "10_Documentation/05_Business_Recommendations_and_Roadmap.md"),
    ("W22", "Portfolio materials", "13_Portfolio/"),
    ("W23", "Microsoft Fabric implementation", "not started (account needed)"),
]
built = {w: AI for w, *_ in WS}
built["W13"] = "Pending (requires a team member in Power BI Desktop; computer use disabled by organisation)"
built["W23"] = "Not started"
rows = []
for wid, name, art in WS:
    r = {"ID": wid, "Workstream": name, "Artifacts": art, "Implemented by": built[wid], "Implemented (date)": "" if built[wid] != AI else "2 Dec 2026"}
    for n in NAMES:
        r[f"Validated by {n}"] = "Pending"
        r[f"{n}: date / evidence of review"] = ""
    r["Notes"] = ""
    rows.append(r)
reg = pd.DataFrame(rows)
# Proposed presentation allocation (20 slides). Provisional: to be adjusted to what each member actually built and validated.
S, J, M = NAMES
ALLOC = [(1, "Title", S), (2, "Perspectives and philosophy", "All three"), (3, "Who will leave, and what can prevent it?", S), (4, "TalentIQ at a glance", S),
         (5, "Three data categories, three purposes", J), (6, "Architecture", J), (7, "Data flow", J), (8, "Data quality", J), (9, "Star schema", J),
         (10, "First year and entry level", M), (11, "Workload and role", M), (12, "Training effectiveness", S), (13, "External context (benchmarks)", M),
         (14, "Model and evaluation", M), (15, "Risk bands and fairness", M), (16, "CHRO dashboard (Power BI)", J), (17, "Web app and assistant", M),
         (18, "Responsible by design (insights, governance)", S), (19, "Recommendations, status and roadmap", S), (20, "Understand, then support", "All three")]
alloc = pd.DataFrame(ALLOC, columns=["Slide", "Title", "Proposed presenter"])
alloc["Status"] = "Provisional: confirm against actual contributions"
note = pd.DataFrame([
    ("Rule", "Record only work a member actually performed or validated, with date and evidence (file, commit, review note)."),
    ("Siddhi Mishra", "Perspective: Applied AI and Intelligent Application Development (focus of her TalentIQ contributions, not a professional designation). Contributions: W24 (commit e5c5b25, PR #2)."),
    ("AI-use disclosure", "AI-assisted development tools were used to support project implementation, debugging, documentation and technical exploration, in accordance with the programme's permitted use of AI agents. Project ownership, direction and accountability remain with the respective team members."),
    ("Team registration", TEAM["registration_status"]),
    ("Presentation balance", "Proposed: " + ", ".join(f"{n} {int((alloc['Proposed presenter'] == n).sum())} slides" for n in NAMES) + "; slides 2 and 20 shared."),
], columns=["Item", "Detail"])
out = ROOT / "00_Project_Management/Contribution_Register.xlsx"
import sys as _sys
(ROOT / "11_Presentation/build/presenters.json").write_text(json.dumps({int(r.Slide): r._3 for r in alloc.itertuples()}, indent=1), encoding="utf-8")
if out.exists() and "--force" not in _sys.argv:
    print("Contribution_Register.xlsx exists: not overwritten (it may contain human review entries). Use --force only to rebuild an empty register.")
    raise SystemExit(0)
with pd.ExcelWriter(out) as w:
    reg.to_excel(w, sheet_name="Contribution_Register", index=False)
    alloc.to_excel(w, sheet_name="Presentation_Allocation", index=False)
    note.to_excel(w, sheet_name="Rules_and_Notes", index=False)
wb = load_workbook(out)
for ws in wb:
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="14324F")
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = 8 if col[0].column_letter == "A" else 30
        for c in col:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if c.value == "Pending":
                c.fill = PatternFill("solid", fgColor="FFF2CC")
    ws.freeze_panes = "B2"
wb.save(out)
(ROOT / "11_Presentation/build/presenters.json").write_text(json.dumps({int(r.Slide): r._3 for r in alloc.itertuples()}, indent=1), encoding="utf-8")
print(alloc["Proposed presenter"].value_counts().to_dict())
