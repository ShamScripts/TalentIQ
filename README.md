# TalentIQ: Workforce Intelligence and Retention Analytics

[![TalentIQ CI](https://github.com/ShamScripts/TalentIQ/actions/workflows/ci.yml/badge.svg)](https://github.com/ShamScripts/TalentIQ/actions/workflows/ci.yml)

An end-to-end people analytics prototype: a hash-verified data pipeline, a star-schema warehouse, an attrition-risk model with a fairness audit, a Power BI report, a Streamlit app and a guarded AI assistant. Built as Project 9 (Workforce Analytics and Employee Attrition Prediction) of the Techoholic capstone programme.

> Predictive analytics should help organizations understand and support their employees, not simply predict who might leave.

![Executive overview in the TalentIQ Streamlit app](13_Portfolio/screenshots/app/hero/01_executive_overview.png)

## The question

Where does attrition concentrate, which factors are associated with it, and what can HR do about it without turning a risk score into a judgement about a person? The data is IBM's fictional HR Analytics dataset (1,470 employees, one undated snapshot), so the findings are **associations in a synthetic organisation**, not causes and not real-world rates.

## Key results (all reproduced by CI on every push)

| Area | Result |
|---|---|
| Data quality | 28 automated checks: 27 pass, 0 fail, 1 informational |
| Attrition rate | 16.1% of employees in the snapshot (237 leavers); highest among employees with 0 to 1 years at the company (34.9%) |
| Model | Logistic regression chosen by cross-validated PR-AUC over a dummy baseline, random forest and LightGBM. Held-out test: ROC-AUC 0.804 (95% CI 0.72 to 0.87), PR-AUC 0.592 against a 0.160 baseline |
| Decision threshold | Chosen on out-of-fold training data only (F2 = 0.20), never on the test set |
| Fairness | Protected attributes excluded from features. Recall gap disclosed: 44% for employees aged 50+ versus 84% for 18 to 29 |
| Training effectiveness | Not measurable from the IBM data (it records training counts, not outcomes). Demonstrated with a clearly labelled **synthetic** module in a separate schema, never used by the model |
| External context (real data) | U.S. total-nonfarm quits (BLS JOLTS): sum of monthly rates 24.2 in 2025, peak 33.1 in 2022. UCI absenteeism (one Brazilian company): records over 24 hours are 3.8% of absences but 34.2% of hours lost. Context only; not comparable with IBM's snapshot rate |

## Architecture

![Architecture: raw file to Bronze, Silver and Gold in DuckDB, then Power BI, Streamlit and the AI assistant](03_Data_Modelling/diagrams/01_architecture.png)

| Layer | Technology |
|---|---|
| Ingestion and medallion layers | Python 3.13, DuckDB, Parquet; SHA-256 verified raw file |
| Warehouse | Star schema: 6 dimensions, workforce snapshot fact, retention risk fact |
| Analytics and ML | SQL (20 named analytics and validation queries, plus 8 for external benchmarks), pandas, scikit-learn, LightGBM, executed Jupyter notebooks |
| BI | Power BI project (PBIP: TMDL model with 27 measures, PBIR report with 6 pages) |
| App | Streamlit (8 modules) with Plotly |
| AI assistant | Rule-based planner over whitelisted, read-only tools with guardrails and numeric validation. An optional LLM planner exists but is **off by default** and has only been tested with mocks |
| Cloud (starter) | Microsoft Fabric PySpark notebooks; local Spark run matches DuckDB exactly (7/7 tables). Not yet run in Fabric |
| External benchmarks | Separate `benchmark` schema: UCI Absenteeism (minimised) and BLS JOLTS (7 series); 14 checks; no IBM keys; never a model input |
| Quality | pytest, GitHub Actions on Ubuntu and Windows, drift monitor, model registry |

## Run it

```bash
git clone https://github.com/ShamScripts/TalentIQ.git
cd TalentIQ
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py                  # rebuild everything from the raw file and run all tests (about 1 minute)
streamlit run app/TalentIQ.py      # http://localhost:8501
```

Windows notes: `10_Documentation/Windows_Setup_and_Run_Guide.md`. Power BI: open `07_PowerBI/TalentIQ/TalentIQ.pbip` in Power BI Desktop and set the `DataFolder` parameter to `<your clone>\data\gold\` (guide: `07_PowerBI/POWERBI_GUIDE.md`). No API key is needed; the optional LLM planner reads `ANTHROPIC_API_KEY` only if you enable it (`.env.example`).

## Repository map

| Folder | Contents |
|---|---|
| `01_Raw_Datasets` | IBM source file (unmodified); minimised UCI and extracted JOLTS benchmark files with hash manifests |
| `02_Data_Engineering` | Ingestion, pipeline runner, loaders |
| `03_Data_Modelling` | Architecture, data-flow and star-schema diagrams; source-to-target mapping |
| `04_SQL_Analytics` | DDL, loads, validation and analytics SQL with saved outputs |
| `05_EDA`, `06_Machine_Learning` | Executed notebooks and figures; model evaluation and fairness investigation |
| `07_PowerBI` | PBIP project and generator |
| `08_AI_Insights` | Grounded insights engine and assistant evaluation |
| `09_Governance`, `10_Documentation` | Governance framework, data-quality report, ML evaluation, architecture review, guides |
| `11_Presentation`, `12_Final_Submission` | Capstone deck and two-page executive summary |
| `app`, `src/talentiq`, `tests` | Streamlit app, reusable package, test suite |
| `fabric`, `mlops`, `rag`, `deploy` | Fabric notebooks, monitoring, retrieval starter, deployment notes |

## Status and limitations

The core implementation is **frozen** as of 3 Dec 2026 (`00_Project_Management/Handover/FINAL_HANDOVER.md`); remaining work is the team's assigned Power BI, Fabric, app and AI tasks.


* **Power BI:** the project is schema-validated, but it has not yet been opened and refreshed in Power BI Desktop, so its KPIs are not yet reconciled against the warehouse.
* **Microsoft Fabric:** notebooks verified locally with PySpark; not yet executed in a Fabric workspace.
* **AI assistant:** rule-based, not generative AI. Development questions 42/42; first unseen hold-out sets scored 8/15 and 9/13 before fixes.
* **Data:** one fictional snapshot. No tenure history, no exit interviews, no real pay benchmarks; see `10_Documentation/11_Dataset_Evaluation_and_Integration_Plan.md`.
* **External benchmarks:** UCI Absenteeism and BLS JOLTS are integrated as separate context data. Neither is joined to IBM employees or used by the model, and neither is comparable with IBM's snapshot attrition rate; see `10_Documentation/12_External_Benchmarks.md`.

## Responsible use

Risk scores describe patterns in fictional data. They are designed to prioritise supportive conversations (career, workload, pay review), never to make or justify decisions about an individual. See `09_Governance/Governance_Framework.md`.

## Team

| Member | Focus in this project |
|---|---|
| Shambhavi Jha | HR and AI-enabled HCM perspective: core analytics, HR interpretation, governance, integration |
| Jessica Thomas | Data analytics: Power BI report and Microsoft Fabric |
| Siddhi Mishra | Streamlit enhancements, retrieval and AI features, MLOps and deployment |

Built with AI assistance (Claude, Anthropic), which the programme permits. Every reported number is produced by code in this repository and re-checked by CI. Contributions are tracked in `00_Project_Management/Contribution_Register.xlsx`.

## Data and licences

* **IBM HR Analytics Employee Attrition & Performance:** ODbL 1.0 (database) and DbCL 1.0 (contents), via [IBM/employee-attrition-aif360](https://github.com/IBM/employee-attrition-aif360). Derived warehouse tables are shared under ODbL 1.0.
* **UCI Absenteeism at Work:** Martiniano, A. & Ferreira, R. (2012), [DOI 10.24432/C5X882](https://doi.org/10.24432/C5X882), CC BY 4.0, minimised.
* **BLS JOLTS:** U.S. Bureau of Labor Statistics, Job Openings and Labor Turnover Survey; public domain, source: BLS.

Full attribution, integrity hashes and changes made: [`DATA_SOURCES.md`](DATA_SOURCES.md).

**Code licence:** not chosen yet. Until the authors add a `LICENSE` file, the code is visible for review but not licensed for reuse.
