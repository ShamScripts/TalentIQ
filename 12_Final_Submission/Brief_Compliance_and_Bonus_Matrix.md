# TalentIQ: brief compliance and bonus evidence matrix | v1.2.0 candidate, 5 Dec 2026

Checked against the official capstone brief (Project Brief 9, *Workforce Analytics & Employee Attrition Prediction Platform*, and the common Mandatory Submission Checklist). The brief itself is programme material and is not published in this repository. Statuses come from executed evidence only; the compliance tracker (`00_Project_Management/TalentIQ_Compliance_Tracker.xlsx`) is the master record.

## 1. Mandatory Submission Checklist (13/13 verified)

| # | Brief item | TalentIQ artefact | Verification |
|---|---|---|---|
| D01 | Problem Statement | `10_Documentation/01_Problem_Statement.md` | Reviewed against Brief 9 |
| D02 | Architecture Diagram | `03_Data_Modelling/diagrams/01_architecture.*` | Compared with the pipeline code |
| D03 | Data Flow Diagram | `03_Data_Modelling/diagrams/02_data_flow.*` | Compared with SQL scripts and loaders |
| D04 | Data Quality Report | `10_Documentation/02_Data_Quality_Report.md` | 28 checks executed on every build (27 pass, 1 info, 0 fail); negative tests |
| D05 | Source-to-Target Mapping | `03_Data_Modelling/Source_to_Target_Mapping.xlsx` | 35/35 source fields; coverage test |
| D06 | Star/Snowflake Schema | `03_Data_Modelling/diagrams/03_star_schema.*`; `04_SQL_Analytics/01_ddl.sql` | Star: 6 dimensions, 2 facts; DDL executed; referential-integrity check |
| D07 | SQL Scripts | `04_SQL_Analytics/*.sql` | Executed by `run_all.py`; all 28 query outputs and the data-quality results (29 CSV files) reproduce byte-for-byte from a clean clone |
| D08 | Python Notebooks | 4 executed notebooks (engineering, EDA, ML, fairness) | Executed headlessly in `run_all.py` |
| D09 | ML Evaluation Report | `10_Documentation/04_ML_Evaluation_Report.md` | Generated from `ml_metrics.json` (test ROC-AUC 0.804, PR-AUC 0.592) |
| D10 | Power BI Dashboard | `07_PowerBI/TalentIQ/TalentIQ.pbip` (6 pages, 27 measures) | Opened, refreshed and exported in Power BI Desktop by Jessica; 11/11 values match SQL |
| D11 | Final Presentation (15-20 slides) | `11_Presentation/TalentIQ_Final_Presentation.pptx` / `.pdf` (20 slides) | OOXML validation; rendered visual check |
| D12 | Executive Summary (2 pages) | `12_Final_Submission/TalentIQ_Executive_Summary.docx` / `.pdf` | Rendered page count = 2 |
| D13 | Business Recommendations & Future Roadmap | `10_Documentation/05_Business_Recommendations_and_Roadmap.md` | Each action linked to an insight ID (validator) |

## 2. Brief 9 requirements

| Brief requirement | How TalentIQ addresses it | Honest limit |
|---|---|---|
| Data sources: HRMS, Payroll, Performance Reviews, Training Records, Exit Data | IBM HR Analytics split into those five subject areas in Bronze/Silver | One fictional, undated snapshot; exit data is an attrition flag only (no exit reasons or dates); training records are counts only, so outcomes use a labelled synthetic module |
| Create employee analytics warehouse | DuckDB + Parquet medallion warehouse, Gold star schema | Local, not a cloud warehouse (Fabric version: see bonus table) |
| Analyze workforce trends | 20 IBM SQL analyses, EDA notebook, insights engine | No time dimension, so "trends" are cross-sectional patterns, not change over time |
| Develop attrition risk model | Logistic regression selected by cross-validation; calibration, thresholds, fairness audit | Associations, not causes |
| Build CHRO dashboard | Power BI project, 6 pages (verified in Desktop) | |
| ML: Attrition Prediction | Test ROC-AUC 0.804, PR-AUC 0.592 (baseline 0.160) | |
| ML: Retention Risk Scoring | Out-of-fold scores for every employee; Low/Medium/High bands (18.1% High hold 59% of leavers) | Governance prohibits individual adverse use |
| KPI: Attrition Rate | 16.1% (237 of 1,470) | Snapshot share, not an annual rate |
| KPI: Employee Satisfaction | Satisfaction index 2.72 / 4; 61.3% job-satisfied | |
| KPI: Training Effectiveness | Synthetic demo: 4,115 enrolments, 85.5% completion, 42.0% pass rate, +8.6 learning gain | Synthetic and labelled as such |
| KPI: Retention Risk | 18.1% of employees in the High band | |
| Clue: tenure and promotions | Attrition 34.9% in years 0-1 at the company; years since promotion by level and role | |
| Clue: salary competitiveness | Internal pay position (below-internal-median share by role) | No market pay benchmark in the data; stated as a limit |
| Clue: learning participation | Training sessions by segment; synthetic programme outcomes | |
| Clue: department-level attrition | Sales 20.6%, Human Resources 19.0% (12 of 63), R&D 13.8% | |
| Success question: which employees are likely to leave and what actions can prevent it? | Answered at **segment** level with a validated model, and with evidence-linked supportive actions to pilot against a comparison group | Individual names are deliberately not surfaced (governance) |

## 3. Bonus items named in the brief

| Bonus item | Status | Evidence | Not done / limit |
|---|---|---|---|
| Microsoft Fabric | **Verified (core pipeline)**: Spark notebooks nb01-nb03 ran in a Fabric workspace on 5 Dec (free trial); Gold KPIs 1,470 / 237 / 16.12% identical to local | `fabric/FABRIC_RUN_LOG.md`; `00_Project_Management/evidence/shambhavi/fabric/` | SQL-endpoint query, risk, demo and benchmark tables and Power BI on Fabric not done |
| Databricks | Not pursued | | Out of scope |
| Real-time Streaming | Not pursued | | Snapshot data; no event source |
| RAG | **Partial**: retrieval stage verified. Extractive hybrid BM25 + TF-IDF retrieval quotes project documents with citations (Siddhi); no LLM generates the answer | `rag/`; recall@3 17/20 on unseen questions (19/20 development) | Live LLM-generated (generative) RAG not verified |
| Agentic AI | **Partial**: assistant plans and calls whitelisted read-only tools with numeric validation and guardrails (rule planner: original unseen evaluation 8/15 and 9/13; post-fix regression 42/42, 15/15, 13/13). The LLM tool-calling planner was tested live with a free local model: 52/75, correct tool 41/57 | `src/talentiq/assistant.py`; `08_AI_Insights/assistant_eval_*`; `08_AI_Insights/ollama_eval/` | The live LLM planner is weaker than the rule planner and stays off by default |
| MLOps | **Verified**: model registry with artefact hash, PSI drift monitor with configurable thresholds, scheduled monitor workflow | `06_Machine_Learning/artifacts/model_registry.json`, `mlops/`, `.github/workflows/model-monitor.yml` | No real new data batches yet; Docker image not built |
| CI/CD | **Verified**: GitHub Actions on Ubuntu and Windows for every push (full rebuild, 71 tests, pip-audit, secret scan) | `.github/workflows/ci.yml` | No automatic deployment |
| Data Lineage | **Verified**: table-level lineage, field-level source-to-target mapping, SHA-256 manifests | `09_Governance/lineage.md`, STTM, `_manifest.json` files | |
| Governance Framework | **Verified**: governance framework, model card, licence and provenance record, prohibited uses enforced by assistant guardrails | `09_Governance/` | |
| AI-powered Decision Support | **Verified**: insights engine (evidence-linked findings), recommendations with insight IDs, guarded assistant, web app | `08_AI_Insights/`, `app/` | Rule-based, not generative, by default |

Additional work beyond the brief: Streamlit web app (8 modules), external real-data benchmarks (UCI, BLS JOLTS; context only), fairness investigation, public sanitized repository.
