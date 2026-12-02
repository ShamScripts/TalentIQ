# TalentIQ Web Application Guide

Run: `pip install -r requirements.txt` then `streamlit run app/TalentIQ.py` (repository root). Data: Gold warehouse (DuckDB, read-only),
SQL outputs, saved model and metrics. Nothing is hard-coded; every KPI is computed by `src/talentiq/data.py` with the same definitions as SQL and DAX.

| Module | What it shows |
|---|---|
| Executive Overview | Headcount, snapshot attrition, satisfaction, high-risk share, training participation; attrition by department and tenure; AI-drafted insights |
| Workforce Analytics | Composition by department, role, level, age band; configurable segment table with suppression |
| Attrition Intelligence | Attrition by any dimension; overtime × tenure heatmap; travel × overtime |
| Compensation & Career | Income by level (leavers vs stayers); internal pay position; promotion recency |
| Experience & Learning | Survey score curves; participation; **synthetic** training-effectiveness demo, labelled |
| Predictive Retention | OOF risk distribution, band back-test, segment risk, drivers, recommendations, hypothetical-profile explorer (never for real people) |
| AI Workforce Assistant | Chat with evidence, caveats and refusals; planner type shown |
| Governance & Transparency | Provenance, DQ results, model card, fairness, responsible use |

Sidebar filters (department, level band, overtime, tenure band) apply to analytics pages; groups under 10 employees are suppressed.
Every page offers an aggregate CSV download. Screenshots: `13_Portfolio/screenshots/app/`. Tests: `tests/test_app.py`.
Deployment readiness: no secrets required; data is public and fictional; set `TALENTIQ_ROOT` if running from another directory.
