# TalentIQ: AI-Powered Workforce Intelligence & Retention Analytics Platform

[![TalentIQ CI](https://github.com/ShamScripts/TalentIQ/actions/workflows/ci.yml/badge.svg)](https://github.com/ShamScripts/TalentIQ/actions/workflows/ci.yml)
&nbsp; **Live app:** [talentiq-capstone.streamlit.app](https://talentiq-capstone.streamlit.app) &nbsp;|&nbsp; **Version:** v1.2.0

An end-to-end people analytics platform: a hash-verified data pipeline, a star-schema warehouse, an attrition-risk model with a fairness audit, a CHRO Power BI dashboard, a Streamlit web application and a guarded workforce assistant, all reading the same governed data.

> Predictive analytics should help organizations understand and support their employees, not simply predict who might leave.

| | |
|---|---|
| Capstone | Project Brief 9 – Workforce Analytics & Employee Attrition Prediction Platform |
| Course | AI for Data Engineering & Analytics, Career Readiness Program for the Academic Year 2026–27 |
| Institution | BITS Pilani, Dubai Campus, with training partner Tecoholic |
| Instructor | K. D. Pathak |
| Team | Shambhavi Jha, Jessica Thomas, Siddhi Mishra |

![Executive overview in the TalentIQ Streamlit app](13_Portfolio/screenshots/app/hero/01_executive_overview.png)

## 1. The business problem

HR leaders need to know **which employees are likely to leave, and what actions can prevent it**, without turning a risk score into a judgement about a person. TalentIQ answers three questions:

1. **Where does attrition concentrate?** By tenure, job level, role, department, overtime and satisfaction.
2. **Which factors are associated with it?** A validated, explainable model with a fairness audit.
3. **What can HR do?** Evidence-linked, supportive actions (workload review, first-year experience, career paths), measured against comparison groups.

The core data is IBM's **fictional** HR Analytics dataset (1,470 employees, one undated snapshot), so the findings are associations in a synthetic organisation, not causes and not real-world rates.

## 2. Features

| Capability | What it does |
|---|---|
| Data engineering | SHA-256 verified ingestion; Bronze, Silver and Gold layers in DuckDB and Parquet; 28 automated data-quality checks on every load |
| Warehouse | Star schema with 6 conformed dimensions, a workforce snapshot fact and a retention-risk fact |
| Analytics | 20 named SQL analytics and validation queries (plus 8 for external benchmarks); executed EDA notebook |
| Attrition model | Logistic regression selected by cross-validated PR-AUC; out-of-fold risk scores and bands; permutation importance; fairness audit by gender and age |
| CHRO dashboard | Power BI project (PBIP): 10 tables, 27 DAX measures, 6 report pages; opened, refreshed and exported in Power BI Desktop with every KPI reconciled to SQL |
| Web application | Streamlit app with 8 modules: executive overview, workforce analytics, attrition intelligence, compensation and career, experience and learning, predictive retention, assistant, governance |
| Workforce assistant | Rule-based planner over whitelisted, read-only aggregate tools with guardrails and numeric validation; method and policy questions answered by quoting project documents with citations (hybrid BM25 + TF-IDF retrieval) |
| Grounded insights | 13 typed insights (observed, prediction, recommendation); every number bound to a verified fact and machine-checked; causal wording blocked |
| External context | UCI Absenteeism at Work and BLS JOLTS quits rates in a separate `benchmark` schema; never joined to employees or used by the model |
| Engineering quality | 71 automated tests; GitHub Actions on Ubuntu and Windows; drift monitor; model registry; pip-audit; secret scanning |
| Cloud (bonus) | Microsoft Fabric PySpark notebooks; the Bronze, Silver and Gold pipeline ran in a Fabric workspace with Gold KPIs identical to the local warehouse |

## 3. Screenshots

| Streamlit: attrition intelligence | Streamlit: predictive retention |
|---|---|
| ![Attrition intelligence](13_Portfolio/screenshots/app/03_attrition_intelligence.png) | ![Predictive retention](13_Portfolio/screenshots/app/06_predictive_retention.png) |
| **Workforce assistant with cited document answer** | **External context (benchmark panel)** |
| ![Assistant answering from project documents with citations](13_Portfolio/screenshots/app/10_assistant_docs_answer.png) | ![Benchmark panel](13_Portfolio/screenshots/app/09_benchmark_panel.png) |

**Power BI CHRO dashboard** (page exported from Power BI Desktop; values reconciled to the warehouse):

![Power BI executive workforce overview](07_PowerBI/exports/page-01.png)

## 4. Architecture

![Architecture: raw file to Bronze, Silver and Gold in DuckDB, then Power BI, Streamlit and the assistant](03_Data_Modelling/diagrams/01_architecture.png)

| Layer | Technology |
|---|---|
| Ingestion and medallion layers | Python 3.13, DuckDB, Parquet; SHA-256 verified raw file |
| Warehouse | Star schema (6 dimensions, 2 facts); declared grain; referential-integrity checks |
| Analytics and ML | SQL, pandas, scikit-learn, LightGBM, executed Jupyter notebooks |
| BI | Power BI project (TMDL semantic model, PBIR report) |
| Application | Streamlit and Plotly |
| Assistant | Guarded rule-based planner; extractive document retrieval with citations; optional LLM planner (off by default, governed by a call budget and identifier guard) |
| Cloud (bonus) | Microsoft Fabric PySpark notebooks with a local Spark parity check (7/7 tables) |
| Quality and MLOps | pytest, GitHub Actions (Ubuntu and Windows), PSI drift monitor, model registry |

Data flow from Bronze to Gold: [`03_Data_Modelling/diagrams/02_data_flow.png`](03_Data_Modelling/diagrams/02_data_flow.png). Star schema: [`03_Data_Modelling/diagrams/03_star_schema.png`](03_Data_Modelling/diagrams/03_star_schema.png).

## 5. Verified results

All figures are produced by code in this repository and re-checked by CI on every push.

| Area | Result |
|---|---|
| Data quality | 28 automated checks: 27 pass, 0 fail, 1 informational |
| Attrition | 16.1% of employees in the snapshot (237 leavers); 34.9% among employees with 0 to 1 years at the company; 30.5% with overtime versus 10.4% without |
| Employee satisfaction | Index 2.72 / 4 (mean of job, environment and relationship satisfaction); 2.51 for leavers versus 2.76 for stayers |
| Model | Held-out test: ROC-AUC 0.804 (95% CI 0.72 to 0.87), PR-AUC 0.592 against a 0.160 baseline; threshold chosen on out-of-fold training data only (F2, 0.20) |
| Retention risk | 18.1% of employees in the High band; observed attrition in that band 52.6% |
| Fairness | Protected attributes excluded from features; recall gap disclosed: 44% for employees aged 50+ versus 84% for 18 to 29 |
| Power BI | 11/11 dashboard values and 2/2 slicer checks match SQL |
| Training effectiveness | Not measurable from the IBM data (training counts only); demonstrated on a clearly labelled synthetic module |
| External context | BLS JOLTS U.S. quits: monthly rates summed to 24.2% in 2025 (peak 33.1% in 2022), an approximation of the annual rate; UCI absences over 24 hours are 3.8% of records but 34.2% of hours lost. Context only, not comparable with IBM's snapshot rate |
| Reproducibility | Clean clones rebuild with ALL STEPS OK and 71 passing tests on Linux, GitHub Actions (Ubuntu and Windows) and a Windows 11 laptop |

## 6. Responsible AI approach

* **Support, not surveillance.** Risk scores are retrospective classifications for aggregate, supportive workforce planning. They are never used to make or justify termination, promotion, pay, discipline or monitoring decisions about an individual.
* **Fairness disclosed, not hidden.** Gender, age and marital status are excluded from model inputs and used only to audit outcomes; the lower recall for employees aged 50+ was investigated and is reported.
* **Grounded outputs.** The assistant answers only from aggregate, verified metrics and project documents with citations; causal, individual and market questions are refused; a numeric guard withholds any number it cannot trace.
* **Data separation.** Fictional, synthetic and real external data are kept in separate schemas, labelled everywhere and never mixed.
* **Privacy and security.** No real or employer data; no employee-level data sent to any external AI service; no secrets in the repository (CI secret scan).

Details: [`09_Governance/Governance_Framework.md`](09_Governance/Governance_Framework.md) and [`09_Governance/Model_Card.md`](09_Governance/Model_Card.md).

## 7. Limitations

* One fictional, undated snapshot: no annual turnover, time trends, exit dates or reasons, and no market pay benchmark.
* Findings are associations, not causes; no intervention effect was measured.
* The test set holds 47 leavers, so intervals are wide; recall is lower for employees aged 50+.
* Training outcomes are not observed; the training-effectiveness KPI is shown only on a synthetic demonstration.
* The assistant is rule-based. On its first unseen evaluation it scored 8/15 and 9/13 before fixes; later 42/42, 15/15 and 13/13 results are regression checks on questions it was tuned on. Document retrieval recall@3 is 0.85 on 20 unseen questions.
* A live LLM planner was evaluated with a free local model (52/75 questions answered; exact expected number 8/22) and stays off by default.
* Fabric covers the core pipeline only (no SQL endpoint, risk, demo or benchmark tables, or Power BI on Fabric).
* Architecture follow-ups (full reloads only, `ROW_NUMBER` surrogate keys, pinned but not locked dependencies) are listed in [`10_Documentation/10_Technical_Architecture_Review.md`](10_Documentation/10_Technical_Architecture_Review.md).

## 8. Run it

```bash
git clone https://github.com/ShamScripts/TalentIQ.git
cd TalentIQ
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py                  # rebuild everything from the raw file and run all tests (about 1 minute)
streamlit run app/TalentIQ.py      # http://localhost:8501

# optional: regenerate the presentation and executive summary (Node.js 18+)
npm install && npm run deck && npm run summary
```

Windows notes: [`10_Documentation/Windows_Setup_and_Run_Guide.md`](10_Documentation/Windows_Setup_and_Run_Guide.md). No API key is needed; the optional LLM planner is enabled only through `.env.example` settings.

### Opening the Power BI dashboard

| Format | Where | How to open |
|---|---|---|
| **PBIP project** (in this repository) | `07_PowerBI/TalentIQ/TalentIQ.pbip` (canonical) and `07_PowerBI/TalentIQ/TalentIQ_verified.pbip` (the Desktop save the verified PDF was exported from) | Power BI Desktop (current version; enable the PBIP/PBIR preview features if prompted). Run `python run_all.py` first, then set the `DataFolder` parameter to `<your clone>\data\gold\` and select **Refresh**. Guide: [`07_PowerBI/POWERBI_GUIDE.md`](07_PowerBI/POWERBI_GUIDE.md) |
| **PBIX file** (single file) | Provided in the academic submission package, not stored in Git | Double-click in Power BI Desktop. If the data path differs on your machine, set the `DataFolder` parameter as above and refresh |
| **Verified PDF export** | `07_PowerBI/exports/TalentIQ_report_verified.pdf` | Any PDF reader; no Power BI needed |

## 9. Repository map

| Folder | Contents |
|---|---|
| `01_Raw_Datasets` | IBM source file (unmodified); minimised UCI and extracted JOLTS benchmark files with hash manifests |
| `02_Data_Engineering` | Ingestion, pipeline runner, loaders |
| `03_Data_Modelling` | Architecture, data-flow and star-schema diagrams; source-to-target mapping |
| `04_SQL_Analytics` | DDL, loads, validation and analytics SQL with saved outputs |
| `05_EDA`, `06_Machine_Learning` | Executed notebooks and figures; model evaluation and fairness investigation |
| `07_PowerBI` | PBIP projects, generator, verified exports |
| `08_AI_Insights` | Grounded insights engine and assistant evaluation |
| `09_Governance`, `10_Documentation` | Governance framework, model card, lineage, data-quality report, ML evaluation, architecture review, guides |
| `11_Presentation`, `12_Final_Submission` | Final deck (PPTX and PDF), demonstration guide, executive summary, project report, submission package builder |
| `app`, `src/talentiq`, `tests` | Streamlit app, reusable package, test suite |
| `fabric`, `mlops`, `rag`, `deploy` | Fabric notebooks, monitoring, document retrieval, deployment notes |
| `00_Project_Management` | Compliance tracker, contribution register, status and execution evidence |

## 10. Team

| Member | Contributions |
|---|---|
| Shambhavi Jha | HR and AI-enabled HCM perspective; project planning and technical implementation: data pipeline, warehouse, analytics, model, app and assistant, governance, documentation, integration, deployment, Microsoft Fabric |
| Jessica Thomas | Data analytics: Power BI Desktop refresh, export and KPI reconciliation of the CHRO report |
| Siddhi Mishra | Applied AI: hybrid document retrieval and the `search_docs` tool for the assistant, MLOps monitor configuration, benchmark panel |

Implementation ownership and each member's independent validation are recorded separately in [`00_Project_Management/Contribution_Register.xlsx`](00_Project_Management/Contribution_Register.xlsx).

**Development methodology and AI-use disclosure.** AI-assisted development tools were used to support project implementation, debugging, documentation and technical exploration, in accordance with the programme's permitted use of AI agents. Project ownership, direction and accountability remain with the respective team members. Every reported number is produced by executed code in this repository and re-checked by CI.

## 11. Acknowledgements

We thank our instructor, **K. D. Pathak**, for his guidance throughout the AI for Data Engineering & Analytics programme, and **BITS Pilani, Dubai Campus** and **Tecoholic** for the opportunity to undertake this capstone as part of the Career Readiness Program for the Academic Year 2026–27.

## 12. Data and licences

* **IBM HR Analytics Employee Attrition & Performance:** ODbL 1.0 (database) and DbCL 1.0 (contents), via [IBM/employee-attrition-aif360](https://github.com/IBM/employee-attrition-aif360). Derived warehouse tables are shared under ODbL 1.0.
* **UCI Absenteeism at Work:** Martiniano, A. & Ferreira, R. (2012), [DOI 10.24432/C5X882](https://doi.org/10.24432/C5X882), CC BY 4.0, minimised.
* **BLS JOLTS:** U.S. Bureau of Labor Statistics, Job Openings and Labor Turnover Survey; public domain, source: BLS.

Full attribution, integrity hashes and changes made: [`DATA_SOURCES.md`](DATA_SOURCES.md).

**Code licence:** not chosen yet. Until the authors add a `LICENSE` file, the code is visible for review but not licensed for reuse.
