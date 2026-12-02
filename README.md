# TalentIQ: AI-Powered Workforce Intelligence & Retention Analytics Platform

**Prototype v1.1 | Techoholic Capstone, Project 9 (Workforce Analytics & Employee Attrition Prediction)**
Shambhavi Jha (Human Resources and AI-enabled Human Capital Management); Jessica Thomas (Data Analytics); Siddhi Mishra (background to be confirmed)  
*Team updated from two to three members on 2 Dec 2026; registration change to be confirmed with the programme (see `00_Project_Management/STATUS.md`).*

> Predictive analytics should help organizations understand and support their employees, not simply predict who might leave.

Employee attrition prediction is a commonly explored topic. We chose it deliberately because it brings together the professional interests and technical perspectives of our team: Shambhavi Jha works in Human Resources and AI-enabled Human Capital Management; Jessica Thomas works in Data Analytics; Siddhi Mishra's professional perspective is to be confirmed. We wanted to combine these perspectives, strengthen our professional portfolios, and learn how data engineering, machine learning and AI can address practical workforce challenges.

**Data:** IBM HR Analytics Employee Attrition & Performance, a *fictional* dataset created by IBM data scientists (1,470 employees, one
undated snapshot), obtained from IBM's GitHub repository `IBM/employee-attrition-aif360`, licensed ODbL 1.0 / DbCL 1.0. Not real employee data;
no employer data is used. A separate, clearly labelled **synthetic** training-effectiveness module demonstrates a KPI the real data cannot measure.
Prototype only: not deployed, not endorsed by any employer. Built with AI assistance (Claude, Anthropic), as permitted by the programme.

## What is in it
| Component | Status (evidence) |
|---|---|
| Hash-verified Bronze/Silver/Gold pipeline, DuckDB star schema | Verified: 28 DQ checks (27 pass, 0 fail, 1 info) |
| SQL analytics (20 queries) and 4 executed notebooks | Verified by `run_all.py` |
| Attrition model + out-of-fold retention risk bands | Verified: held-out ROC-AUC 0.804, PR-AUC 0.592 (baseline 0.160) |
| Fairness audit and age 50+ investigation | Verified; recall gap disclosed (44% vs 84%) |
| Training effectiveness | Observed: not measurable. Synthetic demo: 7/7 checks pass |
| Power BI CHRO report (PBIP: 6 pages, 27 measures) | Schema-valid; Desktop refresh and KPI reconciliation pending (see `00_Project_Management/STATUS.md`) |
| Streamlit app (8 modules) | Verified by headless tests on every page; screenshots in `13_Portfolio/screenshots/app/` |
| AI workforce assistant | Rule-based planner (not generative AI) over guarded read-only tools; dev bank 42/42, unseen hold-outs 8/15 (53%) and 9/13 (69%) before fixes; optional Claude planner tested with mocks only |
| Microsoft Fabric | Not implemented (needs a non-employer account) |

## Quick start
```bash
pip install -r requirements.txt
python run_all.py                 # rebuild data, notebooks, model, demo, docs, then run all tests
streamlit run app/TalentIQ.py     # open http://localhost:8501
```
Power BI: `python 07_PowerBI/build_pbip.py "<absolute path to data\gold\>"`, then open `07_PowerBI/TalentIQ/TalentIQ.pbip` (guide: `07_PowerBI/POWERBI_GUIDE.md`).
Configuration: `config.example.yaml` (copy to `config.yaml`) and environment variables `TALENTIQ_ROOT`, `TALENTIQ_SEED`, optional `ANTHROPIC_API_KEY` + `TALENTIQ_USE_LLM=1`.

## Tech stack
Python 3.13, DuckDB, Parquet, pandas, scikit-learn, LightGBM, Jupyter (nbclient), Power BI (PBIP: TMDL + PBIR), Streamlit, Plotly, pytest, GitHub Actions.

## Repository map
`00_Project_Management` trackers and status | `01_Raw_Datasets` raw CSV | `02_Data_Engineering` ingestion and loaders | `03_Data_Modelling` diagrams and STTM |
`04_SQL_Analytics` SQL and outputs | `05_EDA` | `06_Machine_Learning` | `07_PowerBI` | `08_AI_Insights` insights and assistant evaluation |
`09_Governance` | `10_Documentation` reports | `11_Presentation` deck and viva prep | `12_Final_Submission` executive summary |
`13_Portfolio` case studies, LinkedIn drafts, CV entries, screenshots | `app` Streamlit app | `src/talentiq` reusable package | `tests`.

## Licence and attribution
Code licence: to be chosen by the authors before public release (`13_Portfolio/Licensing_Options.md`). Data: IBM HR Analytics Employee Attrition & Performance, ODbL 1.0 / DbCL 1.0.
