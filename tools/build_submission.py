"""Assemble the Techoholic submission package (13 mandatory deliverables) with a status manifest.
Usage: python tools/build_submission.py   ->  12_Final_Submission/TalentIQ_Submission/ and TalentIQ_Submission.zip
Markdown reports are converted to PDF when pandoc and LibreOffice are available; otherwise the Markdown is included as is."""
import json, shutil, subprocess, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "12_Final_Submission/TalentIQ_Submission"
TRACK = pd.read_excel(ROOT / "00_Project_Management/TalentIQ_Compliance_Tracker.xlsx", sheet_name="Mandatory_Compliance").set_index("ID")
D = {
    "D01_Problem_Statement": ["10_Documentation/01_Problem_Statement.md"],
    "D02_Architecture_Diagram": ["03_Data_Modelling/diagrams/01_architecture.png", "03_Data_Modelling/diagrams/01_architecture.svg", "03_Data_Modelling/diagrams/01_architecture.dot"],
    "D03_Data_Flow_Diagram": ["03_Data_Modelling/diagrams/02_data_flow.png", "03_Data_Modelling/diagrams/02_data_flow.svg", "03_Data_Modelling/diagrams/02_data_flow.dot"],
    "D04_Data_Quality_Report": ["10_Documentation/02_Data_Quality_Report.md", "04_SQL_Analytics/output/dq_results.csv", "04_SQL_Analytics/output/q17_training_demo_dq.csv", "04_SQL_Analytics/output/q22_uci_benchmark_dq.csv", "04_SQL_Analytics/output/q25_jolts_benchmark_dq.csv"],
    "D05_Source_to_Target_Mapping": ["03_Data_Modelling/Source_to_Target_Mapping.xlsx", "03_Data_Modelling/Source_to_Target_Mapping.md"],
    "D06_Star_Schema": ["03_Data_Modelling/diagrams/03_star_schema.png", "03_Data_Modelling/diagrams/03_star_schema.svg", "03_Data_Modelling/diagrams/03_star_schema.dot", "10_Documentation/03_Data_Model.md"],
    "D07_SQL_Scripts": sorted(str(p.relative_to(ROOT)) for p in (ROOT / "04_SQL_Analytics").glob("*.sql")),
    "D08_Python_Notebooks": ["02_Data_Engineering/01_data_engineering.ipynb", "05_EDA/02_eda.ipynb", "06_Machine_Learning/03_ml_attrition_model.ipynb", "06_Machine_Learning/04_fairness_investigation.ipynb"],
    "D09_ML_Evaluation_Report": ["10_Documentation/04_ML_Evaluation_Report.md", "09_Governance/Model_Card.md", "06_Machine_Learning/ml_metrics.json"],
    "D10_Power_BI_Dashboard": ["07_PowerBI/POWERBI_GUIDE.md", "07_PowerBI/TalentIQ_Measures.dax", "07_PowerBI/TalentIQ_Theme.json"],
    "D11_Final_Presentation": ["11_Presentation/TalentIQ_Final_Presentation.pptx", "11_Presentation/Speaker_Script_and_Viva.md", "11_Presentation/Viva_Question_Bank.md", "11_Presentation/Project_Demonstration_Guide.md", "11_Presentation/TalentIQ_Final_Presentation.pdf"],
    "D12_Executive_Summary": ["12_Final_Submission/TalentIQ_Executive_Summary.pdf", "12_Final_Submission/TalentIQ_Executive_Summary.docx"],
    "D13_Recommendations_and_Roadmap": ["10_Documentation/05_Business_Recommendations_and_Roadmap.md"],
}
EXTRA_DIRS = {"D10_Power_BI_Dashboard": ["07_PowerBI/TalentIQ", "07_PowerBI/exports"]}
EXTRA_FILES = {"D10_Power_BI_Dashboard": ["07_PowerBI/TalentIQ.pbix", "07_PowerBI/verification.json"]}


def to_pdf(md: Path, dest: Path) -> bool:
    if not shutil.which("pandoc"):
        return False
    docx = dest / (md.stem + ".docx")
    r = subprocess.run(["pandoc", str(md), "-o", str(docx), "--resource-path", str(md.parent)], capture_output=True)
    if r.returncode:
        return False
    office = shutil.which("soffice") or shutil.which("libreoffice")
    if office:
        subprocess.run([office, "--headless", "--convert-to", "pdf", "--outdir", str(dest), str(docx)], capture_output=True, timeout=180)
    return True


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    rows = []
    for i, (folder, files) in enumerate(D.items(), 1):
        dest = OUT / folder; dest.mkdir(parents=True)
        for f in files + [x for x in EXTRA_FILES.get(folder, []) if (ROOT / x).exists()]:
            src = ROOT / f
            if not src.exists():
                print("MISSING", f); continue
            shutil.copy2(src, dest / src.name)
            if src.suffix == ".md":
                to_pdf(src, dest)
        for d in EXTRA_DIRS.get(folder, []):
            if (ROOT / d).exists():
                shutil.copytree(ROOT / d, dest / Path(d).name, ignore=shutil.ignore_patterns(".pbi", "cache.abf", "localSettings.json", "TalentIQ_verified.*"))
        t = TRACK.loc[f"D{i:02d}"]
        rows.append({"Deliverable": folder.replace("_", " "), "Folder": folder, "Status": t.Status, "Verification": t["Verification method"],
                     "Result": t["Test result"], "Limitation": t["Remaining limitation"]})
    man = pd.DataFrame(rows).fillna("").replace("nan", "")
    team = json.loads((ROOT / "00_Project_Management/team.json").read_text(encoding="utf-8"))
    names = ", ".join(m["name"] for m in team["members"])
    readme = ["# TalentIQ: Techoholic Capstone submission (Project 9)", "", f"Team: {names}.", "",
              "Data: IBM HR Analytics Employee Attrition & Performance (fictional; ODbL 1.0 / DbCL 1.0). A separate, clearly labelled synthetic module demonstrates training effectiveness.",
              "External context (separate, never joined to employees or used by the model): UCI Absenteeism at Work (CC BY 4.0, minimised) and BLS JOLTS (public domain). Full attribution: `DATA_SOURCES.md`.",
              "Full reproducible source: https://github.com/ShamScripts/TalentIQ (`python run_all.py`; CI on Ubuntu and Windows).", "", "Brief compliance, bonus-feature evidence, deployment review and contribution register: `00_Brief_Compliance_and_Bonus/`.", "", "## Deliverables and verification status", "",
              man.to_markdown(index=False), "", "Statuses are copied from `00_Project_Management/TalentIQ_Compliance_Tracker.xlsx`; nothing is marked verified without executed evidence."]
    (OUT / "README_SUBMISSION.md").write_text("\n".join(readme), encoding="utf-8")
    shutil.copy2(ROOT / "DATA_SOURCES.md", OUT / "DATA_SOURCES.md")
    bonus = OUT / "00_Brief_Compliance_and_Bonus"; bonus.mkdir()
    for f in ["12_Final_Submission/Brief_Compliance_and_Bonus_Matrix.md", "deploy/DEPLOYMENT_REVIEW.md", "00_Project_Management/Contribution_Register.xlsx"]:
        if (ROOT / f).exists():
            shutil.copy2(ROOT / f, bonus / Path(f).name)
    man.to_csv(OUT / "submission_manifest.csv", index=False)
    z = shutil.make_archive(str(ROOT / "12_Final_Submission/TalentIQ_Submission"), "zip", OUT.parent, OUT.name)
    print(man[["Folder", "Status"]].to_string(index=False)); print("zip:", z)
    blocked = man[~man.Status.astype(str).str.startswith("Verified")]
    if len(blocked):
        print(f"NOT READY: {len(blocked)} deliverable(s) not fully verified")


if __name__ == "__main__":
    sys.exit(main())
