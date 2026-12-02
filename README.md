# TalentIQ: AI-Powered Workforce Intelligence & Retention Analytics Platform

**Prototype | v1.0 | Techoholic Capstone, Project 9 (Workforce Analytics & Employee Attrition Prediction)**
Team: Shambhavi Jha (HR and AI-HCM) and Jessica Thomas (Data Analytics)

> Predictive analytics should help organizations understand and support employees, not simply predict who might leave.

TalentIQ is an end-to-end people-analytics prototype: a hash-verified data pipeline, a DuckDB star-schema warehouse, executed SQL and
notebooks, an explainable attrition model with out-of-fold retention risk scores, a native Power BI CHRO report, grounded AI insights and a governance pack.

**Data:** IBM HR Analytics Employee Attrition & Performance, a *fictional* dataset created by IBM data scientists (1,470 employees, one undated snapshot),
from IBM's GitHub repository `IBM/employee-attrition-aif360`, licensed ODbL 1.0 / DbCL 1.0. Not real employee data. No employer data is used.
This is a prototype: not deployed, not endorsed by any employer. Built with AI assistance (Claude, Anthropic), as permitted by the programme.

## Results at a glance (all from executed code)
| | |
|---|---|
| Data quality | 28 automated checks: 27 pass, 1 informational, 0 fail; negative tests confirm detection |
| Snapshot attrition | 237 / 1,470 = 16.1% (a snapshot proportion, not annual turnover) |
| Strongest associations | Overtime (30.5% vs 10.4%), 0-1 years tenure (34.9%), job level 1 (26.3%) |
| Model | Logistic regression; held-out ROC-AUC 0.804, PR-AUC 0.592 (baseline 0.160) |
| Risk bands (back-test) | High band: 266 employees, observed attrition 52.6%, holds 59% of leavers |
| Fairness | Gender, age, marital status excluded from inputs; recall gap for age 50+ disclosed |

## Reproduce
```bash
pip install -r requirements.txt
python run_all.py        # pipeline -> executed notebooks -> risk load -> STTM -> insights -> docs -> tests
```
Python 3.13, seed 42. `run_all.py` stops on any DQ failure or test failure. Power BI: see `07_PowerBI/POWERBI_GUIDE.md`.

## Repository map
| Folder | Contents |
|---|---|
| `00_Project_Management` | Execution pack, tracker, `STATUS.md`, `MANIFEST.md` |
| `01_Raw_Datasets` | Raw IBM CSV (ODbL; attribution above) |
| `02_Data_Engineering` | Bronze ingestion, pipeline runner, risk loader, notebook 01, run logs |
| `03_Data_Modelling` | Architecture, data flow and star schema diagrams (DOT + SVG/PNG), STTM |
| `04_SQL_Analytics` | DDL, loads, 28 DQ checks, 16 analytics queries, outputs |
| `05_EDA` | Executed EDA notebook, figures, summary JSON |
| `06_Machine_Learning` | Executed ML notebook, model artifact, metrics, fairness, importance |
| `07_PowerBI` | PBIP project generator and output, DAX, theme, guide |
| `08_AI_Insights` | Facts, grounded insights engine, insights report |
| `09_Governance` | Governance framework, model card, licence and provenance, lineage |
| `10_Documentation` | Problem statement, DQ report, data model, ML evaluation report, recommendations |
| `11_Presentation` | 18-slide editable deck, speaker script and viva questions |
| `12_Final_Submission` | Executive summary (2 pages) and submission manifest |
| `13_Portfolio` | Reserved for v1.1 portfolio materials (after approval) |

## Licence and attribution
Code: to be chosen by the authors before public release. Data: IBM HR Analytics Employee Attrition & Performance, ODbL 1.0 / DbCL 1.0 (see `09_Governance/Data_Licence_and_Provenance.md`).
