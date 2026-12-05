# TalentIQ: AI-Powered Workforce Intelligence & Retention Analytics Platform

| | |
|---|---|
| Programme | Career Readiness Program for the Academic Year 2026–27 |
| Course | AI for Data Engineering & Analytics |
| Capstone | Project Brief 9 – Workforce Analytics & Employee Attrition Prediction Platform |
| Institution | BITS Pilani, Dubai Campus |
| Training partner | Tecoholic |
| Instructor | K. D. Pathak |
| Submitted by | Shambhavi Jha, Jessica Thomas, Siddhi Mishra |
| Submission date | 5 December 2026 |

- GitHub repository: https://github.com/ShamScripts/TalentIQ
- Live application: https://talentiq-capstone.streamlit.app (free tier; may take a minute to wake)
- Version: v1.2.0 (final audited implementation, 5 Dec 2026)

## 1. Overview and objectives

TalentIQ answers the Brief 9 question, *which employees are likely to leave, and what actions can prevent it?*, with one governed platform: a Bronze-Silver-Gold warehouse, SQL analytics, a validated attrition risk model, a CHRO Power BI dashboard, and a Streamlit web application with a guarded workforce assistant.

| Brief 9 requirement | Where |
|---|---|
| Create employee analytics warehouse | Medallion warehouse (DuckDB + Parquet), star schema with 6 dimensions and 2 facts: D06, D07 |
| Analyse workforce trends | 20 analytical SQL queries, EDA notebook, insights engine: D07, D08 |
| Develop attrition risk model | Logistic regression selected by cross-validation, held-out evaluation: D09 |
| Build CHRO dashboard | Power BI, 6 pages, 27 DAX measures: D10 |
| ML: attrition prediction; retention risk scoring | D09 (retrospective classification of one snapshot, not a forecast); out-of-fold risk bands |
| KPIs: attrition rate, employee satisfaction, training effectiveness, retention risk | 16.1%; 2.72 / 4; demonstrated on a labelled synthetic module; 18.1% in the High band |

## 2. Data (three categories, never mixed)

| Category | Source | Licence | Use |
|---|---|---|---|
| Core employee data | IBM HR Analytics Employee Attrition & Performance: 1,470 fictional employees, 35 fields, one undated snapshot, split into logical HR extracts | ODbL 1.0 / DbCL 1.0 | Warehouse, analytics, model |
| Synthetic training module | Seeded, clearly labelled demonstration (IBM records training counts only) | Project-generated | Training-effectiveness KPI demonstration only |
| External benchmarks | UCI Absenteeism at Work (minimised); U.S. BLS JOLTS quits series | CC BY 4.0; public domain | Context only; never joined to employees or used by the model |

Raw files: `02_TalentIQ_Source_Code/01_Raw_Datasets/` (with SHA-256 manifests). Processed data: `02_TalentIQ_Source_Code/data/` (Bronze, Silver, Gold and demo Parquet) and `02_TalentIQ_Source_Code/warehouse/talentiq.duckdb`. Full attribution: `02_TalentIQ_Source_Code/DATA_SOURCES.md`.

## 3. Technology stack

Python 3.13; SQL on DuckDB; Parquet; pandas; scikit-learn (logistic regression, cross-validation, permutation importance); LightGBM (comparison); Jupyter notebooks; Power BI Desktop (PBIP project, DAX); Streamlit; hybrid BM25 + TF-IDF document retrieval; Microsoft Fabric (PySpark notebooks, Lakehouse); GitHub Actions (Ubuntu and Windows), pytest, pip-audit; Ollama (local LLM evaluation only).

## 4. Folder structure

```
README.md                         this file
SUBMISSION_MANIFEST.csv           every file with size and SHA-256
01_Mandatory_Deliverables/        the 13 brief deliverables, ready to read (PDF / DOCX / source formats)
  DELIVERABLES_INDEX.md           deliverable-by-deliverable verification status and limitations
  00_Brief_Compliance_and_Bonus/  brief compliance and bonus matrix, contribution register, deployment review
  D01 ... D13                     one folder per deliverable
  DATA_SOURCES.md                 data provenance and licences
02_TalentIQ_Source_Code/          complete executable project (see its own README.md)
  01_Raw_Datasets/ data/ warehouse/   original and processed datasets, DuckDB warehouse
  02_Data_Engineering/ 04_SQL_Analytics/  Bronze-Silver-Gold pipeline and SQL
  05_EDA/ 06_Machine_Learning/    notebooks, saved model (artifacts/), evaluation outputs and figures
  07_PowerBI/                     Power BI projects (TalentIQ.pbip and TalentIQ_verified.pbip, each with report and semantic model folders), exports
  08_AI_Insights/ rag/ src/ app/  insights engine, document retrieval, assistant, Streamlit app
  fabric/                         Microsoft Fabric notebooks, runbook and run log
  mlops/ tests/ .github/          drift monitor, 71 automated tests, CI workflow
  09_Governance/                  governance framework, model card, lineage, licence and provenance
  00_Project_Management/          compliance tracker, contribution register, status, execution evidence
```

## 5. Deliverable index

| # | Deliverable | Folder (in `01_Mandatory_Deliverables/`) |
|---|---|---|
| 1 | Problem Statement | D01_Problem_Statement |
| 2 | Architecture Diagram | D02_Architecture_Diagram |
| 3 | Data Flow Diagram | D03_Data_Flow_Diagram |
| 4 | Data Quality Report | D04_Data_Quality_Report |
| 5 | Source-to-Target Mapping | D05_Source_to_Target_Mapping |
| 6 | Star Schema | D06_Star_Schema |
| 7 | SQL Scripts | D07_SQL_Scripts |
| 8 | Python Notebooks | D08_Python_Notebooks |
| 9 | ML Evaluation Report (with model card) | D09_ML_Evaluation_Report |
| 10 | Power BI Dashboard (verified PDF; project in source code) | D10_Power_BI_Dashboard |
| 11 | Final Presentation (20 slides, PPTX and PDF) | D11_Final_Presentation |
| 12 | Executive Summary (2 pages) | D12_Executive_Summary |
| 13 | Business Recommendations and Future Roadmap | D13_Recommendations_and_Roadmap |

The consolidated **Project Report** (cover page, acknowledgement, table of contents, all chapters, contribution register) is in `Project_Report/` (DOCX and PDF).

## 6. Reproduce the project

Requires Python 3.12 or 3.13 (Windows, macOS or Linux).

```
cd 02_TalentIQ_Source_Code
python -m venv .venv
.venv\Scripts\activate            (Windows)   or   source .venv/bin/activate   (macOS/Linux)
pip install -r requirements.txt
python run_all.py
```

`run_all.py` re-ingests the raw file (hash-checked), rebuilds Bronze, Silver and Gold, runs the 28 data-quality checks, SQL analytics, notebooks, model, risk scores, insights and the 71 tests, and ends with `ALL STEPS OK`. This exact package was rebuilt from scratch on 5 Dec 2026 with `ALL STEPS OK` and 71 tests passing.

## 7. Open the Power BI dashboard

Three equivalent ways to view the CHRO dashboard:

| Format | Location | How to open |
|---|---|---|
| **PBIX file** | `01_Mandatory_Deliverables/D10_Power_BI_Dashboard/TalentIQ.pbix` | {PBIX_HOW} |
| **PBIP project** | `02_TalentIQ_Source_Code/07_PowerBI/TalentIQ/TalentIQ.pbip` (canonical) and `TalentIQ_verified.pbip` (the Desktop save the verified PDF was exported from) | See the steps below |
| **Verified PDF** | `01_Mandatory_Deliverables/D10_Power_BI_Dashboard/exports/TalentIQ_report_verified.pdf` | Any PDF reader; six pages, every KPI reconciled to SQL |

Opening the PBIP project:

1. Install Power BI Desktop (Windows) and enable the Power BI Project (PBIP) preview features if prompted.
2. Run `python run_all.py` once in `02_TalentIQ_Source_Code` so `data/gold/` exists.
3. Open `02_TalentIQ_Source_Code/07_PowerBI/TalentIQ/TalentIQ.pbip`. Each `.pbip` opens with its own `.Report/` and `.SemanticModel/` folders beside it.
4. The model reads the Gold files through one parameter, `DataFolder` (default `C:\TalentIQ\data\gold\`). Either place the project at `C:\TalentIQ`, or use *Transform data > Edit parameters > DataFolder* and enter this folder's `data\gold\` path with a trailing backslash, then select **Refresh**.

If one project does not open on a machine, try the other: both have the same pages, visuals, theme and model; only report metadata differs.

## 8. Launch the application

Online: https://talentiq-capstone.streamlit.app

Locally (after installing requirements): `streamlit run app/TalentIQ.py` from `02_TalentIQ_Source_Code`, then open http://localhost:8501. The assistant is rule-based by default and needs no API key.

## 9. Key verified results

| Area | Result |
|---|---|
| Workforce | 1,470 employees; 237 leavers; 16.1% attrition in the snapshot; satisfaction 2.72 / 4 |
| Data quality | 28 checks: 27 pass, 1 informational, 0 fail; 35/35 source fields mapped |
| Findings | Sales 20.6%; Sales Representatives 39.8%; overtime 30.5% vs 10.4%; first year at the company 34.9% |
| Model selection | 5-fold CV PR-AUC: logistic regression 0.646, LightGBM 0.617, random forest 0.571, baseline 0.162 |
| Held-out test | ROC-AUC 0.804 (95% CI 0.72-0.87); PR-AUC 0.592 vs 0.160 baseline; 30/47 leavers found (64% recall, 41% precision) |
| Risk scoring | Out-of-fold; High band 18.1% of employees holds 59% of leavers |
| Fairness | Recall 84% for leavers aged 18-29 vs 44% for 50+ (disclosed); age, gender, marital status not model inputs |
| Power BI | 6 pages, 27 measures; 11/11 values match SQL |
| Assistant | Original unseen tests 8/15 and 9/13; post-fix regression 42/42, 15/15, 13/13 |
| Document retrieval | Extractive, with citations: 17/20 on unseen questions |
| Reliability | 71 tests on Ubuntu and Windows CI; pip-audit clean; fresh clone reproduces all 29 CSV outputs; Windows 11 laptop build ALL STEPS OK |
| Microsoft Fabric | Bronze, Silver, Gold notebooks ran in a Fabric Lakehouse; Gold KPIs 1,470 / 237 / 16.12% identical to local |

## 10. Bonus features

| Bonus | Status |
|---|---|
| Microsoft Fabric | Partial: core Bronze-Silver-Gold pipeline run in Fabric (evidence: `fabric/FABRIC_RUN_LOG.md`, `00_Project_Management/evidence/shambhavi/fabric/`); risk, benchmark and Power BI layers not moved |
| RAG | Partial: extractive retrieval with citations; generative RAG not part of the default system |
| Agentic AI | Partial: tool-calling rule-based assistant with guardrails; local LLM planner evaluated (52/75) and kept off by default |
| MLOps | Implemented: model registry with hash, PSI drift monitor, scheduled workflow |
| CI/CD | Implemented: GitHub Actions on Ubuntu and Windows; public app deployment |
| Data lineage | Implemented: table lineage, field-level source-to-target mapping, SHA-256 manifests |
| Governance framework | Implemented: framework, model card, fairness audit, prohibited uses enforced |
| AI-powered decision support | Implemented: insights engine, evidence-linked recommendations, assistant, web app |
| Databricks, real-time streaming | Not pursued |

## 11. Known limitations

- IBM data is fictional and a single undated snapshot: 16.1% is a share of employees, not an annual turnover rate, and there are no trends over time.
- The model classifies who left in that snapshot; it is not a validated forecast of future resignations.
- Findings are associations, not causes; recommendations are framed as pilots with comparison groups.
- Training-effectiveness outcomes are synthetic and labelled; real outcomes are not validated.
- Compensation analysis is internal only; there is no external salary benchmark.
- The model is less accurate for older employees (age recall gap, disclosed); risk scores must not be used for individual employment decisions.
- The live LLM planner is weaker than the rule-based assistant and is not used by default.

## 12. Contributions and disclosure

Implementation ownership and each member's independent validation are recorded separately in `01_Mandatory_Deliverables/00_Brief_Compliance_and_Bonus/Contribution_Register.xlsx`. {VALIDATION_STATUS}

**AI-use disclosure.** AI-assisted development tools were used to support project implementation, debugging, documentation and technical exploration, in accordance with the programme's permitted use of AI agents. Project ownership, direction and accountability remain with the respective team members.
