# Technical blueprint \| Proposed implementation

## Business and data foundation

Build a CHRO decision-support prototype using public workforce data.
Candidate datasets: IBM HR Analytics Employee Attrition & Performance,
HRDataset and other credible public datasets. Verify source URL,
license, version, row count, schema, label definition, missingness, time
coverage and suitability before selection. IBM is a candidate, not a
confirmed source. Normalize a coherent flat dataset into logical HRMS,
payroll, performance, training and exit extracts if appropriate;
disclose common origin. Add synthetic data only for clearly labelled
demonstration gaps, never to inflate model performance. Prefer genuine
training outcome data; if unavailable, explicitly mark training
effectiveness unmeasurable and separately show participation or a
labelled demonstration proxy. Do not claim salary competitiveness
without external benchmarks.

## Architecture and engineering

Preferred: Fabric workspace/OneLake Lakehouse, Bronze raw immutable
extracts with ingestion metadata, Silver standardized validated records,
Gold dimensional tables and analytical outputs. Local fallback: DuckDB,
Parquet and Python. Use PySpark if available and useful. Create diagrams
(editable source plus export), data dictionary, lineage,
source-to-target mapping with
field/type/transformation/validation/provenance, and data quality report
from executed checks. Check uniqueness, nulls, allowed values, ranges,
referential integrity and row reconciliation. Record failures and
resolution. Define table grain and keys before loading. Candidate
dimensions: employee, department, role, date (only if supported),
employment. Candidate facts: workforce snapshot, payroll, performance,
training and exits, only at supported grain. Avoid fake dates and
history. SQL scripts must build/load/validate tables and answer business
questions. Use consistent metric definitions across all layers.

## EDA and machine learning

Analyze department, role, tenure, promotion, pay, overtime,
satisfaction, work-life balance, training and performance. Distinguish
associations from causal effects. A snapshot attrition proportion is not
an annual turnover rate. Compare dummy baseline, logistic regression and
tree-based models (random forest/gradient boosting if justified). Split
before preprocessing; use stratified or temporal validation as
appropriate, pipelines, fixed seeds, cross-validation and held-out
testing. Exclude target-derived fields and post-exit information. Fit
resampling only on training folds. Report confusion matrix, precision,
recall, F1, ROC-AUC, PR-AUC, calibration and accuracy; choose threshold
on validation data, not test. Save model, preprocessing and evaluation
artifacts. Derive risk score from validated probability; justify
categories and thresholds. Use out-of-fold or held-out predictions for
evaluation. Retrospective classification is not validated future risk;
label accordingly. Use SHAP or permutation importance, explain
limitations, and assess subgroup performance where sample sizes permit.
Do not use individual scores for adverse employment decisions. Prefer
aggregate segments for public demo.

## BI and AI

Native Power BI report: (1) executive workforce overview, (2) attrition
intelligence, (3) compensation and career growth, (4) employee
experience and development, (5) predictive retention intelligence.
Include slicers, clear KPI definitions, navigation, appropriate
drill-through and accessible navy/teal design. Implement and test DAX,
relationships and filters; reconcile counts and measures to SQL/Python.
Save PBIX/PBIP or accessible service artifact with evidence. No mockup
substitution. AI insights must use verified aggregate metrics, cite
supporting values, distinguish observed findings, predictions and
recommendations, and refuse unsupported conclusions. If no LLM access,
record blocker and provide a separately labelled deterministic summary
baseline; do not call it generative AI. Optional assistant can use
structured query tools or RAG if grounded and genuinely useful.

## Governance and reproducibility

Public or properly licensed data only; no confidential employer records.
Document data minimization, access, fairness, human oversight, model
card, appropriate reliance and prohibited uses. No automated
termination, promotion denial or discipline. Provide dependency lock or
pinned requirements, config, seed, run commands, tests, logs and
environment instructions. No secrets in repo. Keep raw data out of
public repository if license requires. Test from clean environment if
feasible.

## Portfolio extension (after mandatory compliance)

Streamlit application using actual Gold tables and saved models, with
executive overview, workforce, attrition, compensation, retention, AI
assistant and governance. Include real filters and downloadable
aggregate reports. Optional CI, model monitoring and lineage.
Public-ready README, architecture, real screenshots, demo storyboard,
technical/business case study, LinkedIn launch and carousel outline, CV
bullets for both students and interview guide. No invented savings or
deployment claims. Version 1.0 is the capstone; unfinished enhancements
go to 1.1 or 2.0.
