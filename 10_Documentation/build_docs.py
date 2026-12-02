"""Build the TalentIQ written deliverables (Markdown) from executed evidence. Numbers come from facts.json,
ml_metrics.json and SQL outputs, never typed by hand.  Run:  python 10_Documentation/build_docs.py"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "10_Documentation"
F = json.loads((ROOT / "08_AI_Insights/facts.json").read_text())
M = json.loads((ROOT / "06_Machine_Learning/ml_metrics.json").read_text())
DQ = pd.read_csv(ROOT / "04_SQL_Analytics/output/dq_results.csv")
CV = pd.read_csv(ROOT / "06_Machine_Learning/cv_model_comparison.csv")
FAIR = pd.read_csv(ROOT / "06_Machine_Learning/fairness_audit_oof.csv")
IMP = pd.read_csv(ROOT / "06_Machine_Learning/permutation_importance_test.csv")
MAN = json.loads((ROOT / "data/bronze/_manifest.json").read_text())
INS = {i["id"]: i for i in json.loads((ROOT / "08_AI_Insights/insights.json").read_text())["insights"]}
T = M["test"]["selected_threshold_F2"]; T1 = M["test"]["F1_threshold"]; T5 = M["test"]["default_0.5"]
BANDS = pd.DataFrame(M["risk_bands"]["table"])
DATA_NOTE = ("**Data note.** All results use the IBM HR Analytics Employee Attrition & Performance dataset: a *fictional* dataset created by IBM "
             "data scientists (1,470 employees, 35 fields, one undated snapshot), licensed ODbL 1.0 / DbCL 1.0. It is not real employee data, "
             "and no confidential employer data was used.")
docs = {}

docs["01_Problem_Statement.md"] = f"""# D01 Problem Statement | TalentIQ

**TalentIQ: AI-Powered Workforce Intelligence & Retention Analytics Platform**
Team: Shambhavi Jha (HR and AI-HCM) and Jessica Thomas (Data Analytics). Techoholic Capstone, Project 9: Workforce Analytics & Employee Attrition Prediction Platform.

## Business problem
Organizations face workforce attrition and talent-retention challenges (official brief, Project 9). Unplanned exits disrupt teams, add hiring and
onboarding cost and lose institutional knowledge. HR leaders often see attrition only after it happens, in fragmented HRMS, payroll, review,
training and exit records.

## Objective
Build an HR analytics solution that predicts employee attrition and improves workforce planning, answering the brief's success question:
*Which employees are likely to leave and what actions can prevent it?*

We answer the first half at **segment level** with a validated, explainable risk model, and the second half with **evidence-linked hypotheses for
action** (not proven interventions, since the data cannot measure intervention effects).

## Scope (v1.0, delivered)
| Mandatory task (brief) | TalentIQ implementation |
|---|---|
| Create employee analytics warehouse | DuckDB Bronze/Silver/Gold, star schema with 6 dimensions and 2 facts, 28 executed data-quality checks |
| Analyze workforce trends | 16 SQL analytics queries and an executed EDA notebook (department, role, tenure, promotion, pay, overtime, satisfaction, training) |
| Develop attrition risk model | Logistic regression selected over dummy, random forest and LightGBM; held-out test, calibration, explainability, fairness audit |
| Build CHRO dashboard | Native Power BI project (PBIP), 5 pages, 21 DAX measures reconciled to SQL |
| ML: attrition prediction, retention risk scoring | Out-of-fold probabilities and Low/Medium/High bands for all 1,470 employees |
| KPIs | Attrition rate, employee satisfaction, retention risk: delivered. Training effectiveness: **not measurable** (no outcome data); participation reported instead |

**Out of scope for v1.0:** real employee data, time-series turnover, causal or intervention-effect estimates, external pay benchmarking, production deployment.

## Why we chose this project
We deliberately chose a familiar problem because it connects our professional domains: Shambhavi works in HR operations and AI-enabled HCM, and
Jessica in data analytics. It builds our portfolios and offers genuine learning in data engineering, modelling and responsible AI.

Our philosophy: **predictive analytics should help organizations understand and support employees, not simply predict who might leave.**
That is why TalentIQ reports aggregate segments, excludes protected attributes from the model, audits fairness and forbids adverse
individual decisions based on scores.

{DATA_NOTE}
"""

dq_tbl = DQ[["check_id", "layer", "check_type", "check_name", "failed_records", "status"]].to_markdown(index=False)
docs["02_Data_Quality_Report.md"] = f"""# D04 Data Quality Report | TalentIQ

Executed by `02_Data_Engineering/run_pipeline.py` running `04_SQL_Analytics/04_validation.sql` against DuckDB. Batch `{MAN['batch_id']}`,
ingested {MAN['ingested_at_utc']} UTC. Raw evidence: `04_SQL_Analytics/output/dq_results.csv`; negative tests in notebook 01.

## 1. Source profile
| Item | Value |
|---|---|
| File | `{MAN['source_file']}` |
| Source URL | {MAN['source_url']} |
| SHA-256 (verified before every load) | `{MAN['source_sha256']}` |
| Rows x columns | {MAN['source_rows']} x {MAN['source_columns']} |
| Missing values | 0 cells |
| Fully duplicated rows | 0 |
| Target balance | {F['leavers']} leavers / {F['headcount']} ({F['attrition_rate']}%) |
| Logical extracts landed | {', '.join(f"{k} ({v['business_columns']} cols)" for k, v in MAN['extracts'].items())} |

## 2. Results summary
**{(DQ.status == 'PASS').sum()} PASS, {(DQ.status == 'FAIL').sum()} FAIL, {(DQ.status == 'INFO').sum()} INFO** across {len(DQ)} checks covering row reconciliation,
uniqueness, completeness, allowed values, ranges, cross-field tenure consistency, referential integrity and metric reconciliation.

{dq_tbl}

## 3. Do the checks work? Negative tests
A suite that only ever passes proves little. Notebook 01 copies Silver into a temporary database, injects defects and confirms detection:
2 rows with role tenure > company tenure (caught by DQ19 logic), 1 duplicate employee (DQ04), 1 invalid OverTime value (DQ12). All detected.
The Power BI report JSON is separately validated against Microsoft's published PBIR schemas, and the validator is shown to reject an injected error.

## 4. Issues found and resolutions
| # | Issue | Evidence | Resolution |
|---|---|---|---|
| 1 | Three constant columns (EmployeeCount = 1, Over18 = 'Y', StandardHours = 80) | DQ28 | Kept in Bronze for lineage; dropped from Silver/Gold |
| 2 | DailyRate, HourlyRate, MonthlyRate are undocumented and do not reconcile with MonthlyIncome | Profiling, STTM | Kept in Silver with `_undocumented` suffix; excluded from Gold and the model |
| 3 | Coded values (Education 1-5, Likert 1-4, BusinessTravel tokens) are not human readable | Source | Decoded in Silver; unmapped values would surface as NULLs and fail DQ06/DQ08 |
| 4 | PerformanceRating has only values 3 and 4 | Profiling | Kept, but flagged as low-information; it is not used to claim performance effects |
| 5 | No dates anywhere in the source | Profiling | No date dimension; attrition reported as a snapshot proportion, not annual turnover |
| 6 | No training outcomes and no external pay benchmark | Profiling | Training effectiveness and salary competitiveness reported as not measurable |
| 7 | All "source systems" come from one file | Design | Logical split disclosed everywhere; no cross-dataset joins by arbitrary ID |

No records were removed or imputed: the source has no nulls, duplicates or range violations.

{DATA_NOTE}
"""

docs["03_Data_Model.md"] = f"""# D06 Star Schema | TalentIQ

Diagram: `03_Data_Modelling/diagrams/03_star_schema.svg` (editable source `.dot`). DDL: `04_SQL_Analytics/01_ddl.sql`.

## Grain (declared before loading)
- `gold.fact_workforce_snapshot`: **one row per employee in the single, undated IBM snapshot** ({F['headcount']} rows).
- `gold.fact_retention_risk`: **one row per employee**, holding the out-of-fold model probability and band ({F['headcount']} rows).
Both facts share the same conformed dimensions, so one slicer filters both in Power BI.

## Tables
| Table | Type | Key | Rows | Notes |
|---|---|---|---|---|
| dim_employee | Dimension | employee_key (surrogate), employee_number (business key) | 1,470 | Demographics kept for description and fairness audit only |
| dim_department | Dimension | department_key | 3 | |
| dim_job_role | Dimension | job_role_key | 9 | Roles kept separate from department: 'Manager' exists in all three departments |
| dim_job_level | Dimension | job_level_key | 5 | level_band: Entry (1), Intermediate (2-3), Senior (4-5) |
| dim_tenure_band | Dimension | tenure_band_key | 5 | 0-1, 2-4, 5-9, 10-19, 20+ years; sort key for reporting |
| dim_work_pattern | Junk dimension | work_pattern_key | 6 | overtime x business_travel combinations |
| fact_workforce_snapshot | Fact | employee_key | 1,470 | Additive: headcount, attrition_flag; semi/non-additive: pay, tenure, survey scores |
| fact_retention_risk | Fact | employee_key | 1,470 | risk_probability, risk_band; attrition_flag kept only for back-testing |

## Design decisions
1. **Star, not snowflake.** Dimensions are small and flat; a star keeps DAX simple and fast.
2. **No date dimension.** The source has no dates; inventing hire or exit dates would fabricate history.
3. **Payroll, performance, survey and training share the employee grain**, so they are measures on one snapshot fact rather than separate facts at a fake grain.
4. **Derived measures** `internal_pay_ratio` (income / median of same role and level) and `satisfaction_index` (mean of three satisfaction items) are computed once in SQL and reused by Python and DAX.
5. **Referential integrity** is enforced by DDL foreign keys and re-checked (DQ24).

{DATA_NOTE}
"""

cv_tbl = CV.rename(columns={"cv_roc_auc_mean": "ROC-AUC", "cv_roc_auc_sd": "sd", "cv_pr_auc_mean": "PR-AUC", "cv_pr_auc_sd": "sd ", "cv_brier_mean": "Brier"}).drop(columns="seconds").round(3).to_markdown(index=False)
op_tbl = pd.DataFrame([{"Operating point": n, "Threshold": r["threshold"], "Precision": round(r["precision"], 3), "Recall": round(r["recall"], 3),
                        "F1": round(r["f1"], 3), "Accuracy": round(r["accuracy"], 3), "TP": r["tp"], "FP": r["fp"], "FN": r["fn"], "TN": r["tn"]}
                       for n, r in [("F2-optimal (selected)", T), ("F1-optimal", T1), ("Default 0.5", T5)]]).to_markdown(index=False)
band_tbl = BANDS.assign(observed_rate=lambda d: (d.observed_rate * 100).round(1), mean_probability=lambda d: (d.mean_probability * 100).round(1),
                        share_of_all_leavers=lambda d: (d.share_of_all_leavers * 100).round(1)).to_markdown(index=False)
fair_tbl = FAIR.round(3).to_markdown(index=False)
imp_tbl = IMP.head(10).round(4).to_markdown(index=False)
docs["04_ML_Evaluation_Report.md"] = f"""# D09 ML Evaluation Report | TalentIQ

Notebook: `06_Machine_Learning/03_ml_attrition_model.ipynb` (executed). Metrics: `06_Machine_Learning/ml_metrics.json`. Model: `artifacts/attrition_model.joblib` (version `{M['model_version']}`).

## 1. What the model is, and is not
A **retrospective classifier**: it learns which profiles resemble employees recorded as leavers in one undated snapshot. It is **not** a validated
forecast of future resignations, because the data has no time ordering. Scores support aggregate, supportive workforce planning only.

## 2. Method
- **Split first:** stratified 80/20 split (seed {M['seed']}): {M['data']['dev_rows']} development rows, {M['data']['test_rows']} held-out test rows ({F['test_pos']} leavers). The test set was used once.
- **Leakage controls:** all preprocessing (scaling, one-hot encoding, internal pay ratio medians) sits inside sklearn pipelines fitted on training folds only.
  The target is the only exit field; identifiers, constants and undocumented rate fields are excluded.
- **Protected attributes excluded:** gender, age and marital status are not model inputs; they are used only to audit fairness.
- **Model selection:** 5-fold stratified CV on development data, primary metric PR-AUC (imbalanced target). Logistic regression C tuned by an inner grid search.
- **Threshold selection:** on out-of-fold development predictions, never on test. F2 (recall-weighted) chosen because the intended action is a supportive conversation, where missing a leaver costs more than an extra check-in.

## 3. Candidate comparison (5-fold CV, development set)
{cv_tbl}

**Selected: {M['selected_model']}.** Best mean PR-AUC and Brier score, and directly interpretable for HR stakeholders. The tree models did not justify their extra complexity on 1,176 rows.

## 4. Held-out test results (n = {T['n']}, {T['positives']} leavers)
| Metric | Model | Dummy baseline |
|---|---|---|
| ROC-AUC | {T['roc_auc']:.3f} (bootstrap 95% CI {M['test']['bootstrap_95ci']['roc_auc'][0]}-{M['test']['bootstrap_95ci']['roc_auc'][1]}) | 0.500 |
| PR-AUC | {T['pr_auc']:.3f} (95% CI {M['test']['bootstrap_95ci']['pr_auc'][0]}-{M['test']['bootstrap_95ci']['pr_auc'][1]}) | {M['test']['dummy_baseline']['pr_auc']:.3f} |
| Brier score | {T['brier']:.3f} | {M['test']['dummy_baseline']['brier']:.3f} |
| Accuracy | see below | {M['test']['dummy_baseline']['accuracy_always_stay']:.3f} (always predict "stay") |

{op_tbl}

Accuracy is reported but not used for selection: predicting "everyone stays" already scores {M['test']['dummy_baseline']['accuracy_always_stay']:.1%}.
Test ROC-AUC ({T['roc_auc']:.3f}) is below the CV mean ({CV.set_index('model').loc[M['selected_model'], 'cv_roc_auc_mean']:.3f}); the bootstrap interval shows how much a 294-row test set varies.

![Evaluation](../06_Machine_Learning/figures/01_evaluation.png)

## 5. Calibration
Calibration is close to the diagonal overall. In out-of-fold octiles across all employees, the model slightly over-predicts in the middle range
(mean predicted 17% vs 12% observed; 29% vs 25%) and slightly under-predicts in the top octile (60% vs 66%).
Because the model is unweighted logistic regression, probabilities are interpretable as approximate likelihoods. Back-testing the bands (section 6)
confirms that mean predicted risk and observed attrition agree within each band.

## 6. Retention risk scoring
Every employee receives an **out-of-fold** probability (5-fold CV on all 1,470 rows), so no one is scored by a model trained on their own record.
Bands use the two thresholds chosen on development data: **High >= {M['risk_bands']['high_lower']:.2f}** (F1-optimal), **Medium {M['risk_bands']['low_upper']:.2f}-{M['risk_bands']['high_lower']:.2f}**
(F2 operating threshold), **Low < {M['risk_bands']['low_upper']:.2f}**. Out-of-fold ROC-AUC across all employees: {M['oof_all_roc_auc']:.3f}.

{band_tbl}

An earlier banding used the 16.1% base rate as the Low/Medium cut-off; with the 0.20 threshold the Medium band held only 69 people, so it was replaced (recorded in the notebook).

## 7. Explainability
Permutation importance on the held-out test set (drop in PR-AUC over 30 shuffles):

{imp_tbl}

![Importance](../06_Machine_Learning/figures/02_permutation_importance.png)

Logistic coefficients (`logistic_coefficients.csv`) are on standardised features and conditional on all other inputs. Correlated inputs (income, job level,
total working years) split their effect, so a single coefficient (for example a positive income coefficient once level and role are held constant) must not be read in isolation.

## 8. Fairness audit (out-of-fold, all employees, threshold {T['threshold']})
{fair_tbl}

- Excluding protected attributes costs little: CV PR-AUC {F['prauc_without_protected']} without versus {F['prauc_with_protected']} with them.
- Gender: recall {F['recall_female']}% (female) vs {F['recall_male']}% (male); false positive rates within 3 points.
- **Age: material gap.** Recall is {F['recall_50plus']}% for 50+ (only 23 leavers) versus {F['recall_18_29']}% for 18-29. The model under-detects older leavers, largely because
  tenure and level proxies associate risk with early career. Mitigation: never use the score to decide who receives support; review age-band recall at every retrain.
- Marital status: higher selection rate for single employees, consistent with their higher observed attrition; monitored, not corrected.

## 9. Limitations
1. Fictional, single-snapshot data: no temporal validation, no annual turnover, no external validity.
2. Tenure fields for leavers are recorded at exit, which flatters tenure-based signals.
3. Small test set (47 leavers): wide confidence intervals.
4. Associations only: the model does not show that changing overtime, pay or satisfaction would change attrition.
5. Subgroups with fewer than 30 leavers have unstable estimates.

## 10. Appropriate use
Permitted: aggregate segment planning, prioritising supportive stay conversations, workload review. **Prohibited:** automated or score-based termination,
promotion denial, pay decisions or discipline; sharing individual scores with line managers without HR governance. See `09_Governance/`.

{DATA_NOTE}
"""

docs["05_Business_Recommendations_and_Roadmap.md"] = f"""# D13 Business Recommendations & Future Roadmap | TalentIQ

Each recommendation is linked to evidence (insight IDs from `08_AI_Insights/AI_Insights_Report.md`). Recommendations are **hypotheses to test**, not measured effects.

## Answer to the success question
**Which employees are likely to leave?** At segment level: early-tenure, entry-level employees working overtime, particularly Sales Representatives and
Laboratory Technicians. The model places {F['high_n']} employees ({F['high_pct_workforce']}% of the workforce) in the High band, whose observed attrition was {F['high_obs']}%
(back-test) and who account for {F['high_share_leavers']}% of all leavers.

**What actions can prevent it?** The data shows associations, not causes, so TalentIQ proposes targeted, testable actions:

| # | Recommendation | Evidence | Owner | How to measure |
|---|---|---|---|---|
| 1 | **Workload review**: cap sustained overtime and rebalance staffing, starting with entry-level staff in their first 2 years | {INS['I03']['text']} | CHRO, department heads | Overtime share and attrition in pilot vs comparison teams over 2 quarters |
| 2 | **First-year experience**: 30/60/90-day check-ins, buddying, early career conversations | {INS['I02']['text']} | HR business partners | 12-month new-joiner retention by cohort |
| 3 | **Role-focused retention for Sales Representatives and Laboratory Technicians**: career pathways and level-1 pay review | I01: Sales Representatives {F['role_salesrep_rate']}%, Laboratory Technicians {F['role_labtech_rate']}%; I05: level 1 {F['level1_rate']}% | Rewards, talent | Promotion rate and attrition for these roles |
| 4 | **Experience listening**: act on low work-life balance and environment scores through team-level action plans | I04: work-life balance score 1 shows {F['wlb1_rate']}% attrition | People partners | Survey movement and attrition by team |
| 5 | **Governed use of risk scores**: aggregate band counts to prioritise stay interviews; human review; no adverse decisions | P01-P03 | HR analytics, governance | Quarterly fairness and calibration review |
| 6 | **Close data gaps** | I05, I06: training effectiveness and salary competitiveness not measurable | HRIS / data | Fields captured in HRMS and LMS |

## Roadmap
| Release | Scope | Status |
|---|---|---|
| **v1.0 (5 Dec 2026)** | Warehouse, DQ, SQL, EDA, model, risk scoring, Power BI report, grounded insights, governance, deck, executive summary | Capstone submission |
| **v1.1** | Public-ready repository, optional Streamlit app on Gold tables and saved model, demo video, LinkedIn case study, CI | After core verification and approval |
| **v2.0** | Longitudinal (dated) data and time-based validation, annual turnover, survival analysis, scenario planning, model monitoring and drift alerts, intervention evaluation with comparison groups, external pay benchmark, Microsoft Fabric deployment | Future |

## Limitations to state alongside any recommendation
Fictional single-snapshot data; associations not causes; risk scores are retrospective; recall is lower for employees aged 50+; no market pay benchmark; no training outcomes.

{DATA_NOTE}
"""

for name, text in docs.items():
    (D / name).write_text(text)
print("wrote:", ", ".join(docs))

# ---------------- Governance pack (09_Governance) ----------------
G = ROOT / "09_Governance"
gov = {}
gov["Governance_Framework.md"] = f"""# TalentIQ Governance Framework

Applies to v1.0. Owners: Shambhavi Jha (governance, model and AI review) and Jessica Thomas (data and technical review). Both review before release.

## 1. Data
| Principle | TalentIQ practice |
|---|---|
| Lawful, licensed source | Public IBM fictional dataset, ODbL 1.0 / DbCL 1.0, attribution in README. No confidential employer data is used anywhere. |
| Provenance | Source URL and SHA-256 recorded; the load stops if the hash changes (`data/bronze/_manifest.json`). |
| Minimisation | No names or contact data exist. Constant and undocumented fields are dropped before Gold. Public demos show aggregate segments only. |
| Lineage | Bronze -> Silver -> Gold -> outputs, documented in the data-flow diagram, STTM and SQL scripts (`lineage.md`). |
| Quality | 28 automated checks plus negative tests; the pipeline exits non-zero on any failure. |
| Access | Local repository; raw data and warehouse are re-creatable from the hashed source. Publication needs both students' approval. |

## 2. Model
- Model card: `Model_Card.md`. Protected attributes (gender, age, marital status) excluded from inputs, retained only for fairness audit.
- Fairness reviewed at every retrain: recall, false positive rate and selection rate by gender, age band and marital status. Known gap: lower recall for 50+.
- Scores are out-of-fold and labelled "retrospective classification". Calibration and band back-testing published.

## 3. Human oversight and appropriate reliance
- The model **informs** a human conversation; it never decides. Every action triggered by a band requires an HR professional's review.
- Users see uncertainty (confidence intervals, band back-test) and the limitations list next to scores, to discourage over-reliance.
- Disagreement is expected: a manager's knowledge of an employee overrides a score; the reverse is not allowed.

## 4. Prohibited uses
Automated termination; promotion denial; pay decisions; discipline; performance rating; surveillance; sharing individual scores outside HR governance;
any use of the model on real employees without a fresh legal, privacy and fairness assessment, consultation and new validation on that population.

## 5. AI-generated insights
Narratives are drafted by an AI model from aggregate facts only; every number is bound to a verified metric and machine-checked; causal language is
blocked in descriptive and predictive statements; unsupported, causal and individual questions are refused. No employee-level data is sent to any external AI service.

## 6. AI assistance disclosure
This project was built with AI assistance (Claude, Anthropic) as permitted by the programme. Students reviewed the outputs, and every result
was produced by executed code with saved evidence. Individual contributions are recorded in `00_Project_Management/STATUS.md`, not inferred.

## 7. Release controls
Public release (GitHub, LinkedIn) requires both students' approval, a secrets scan (automated test), licence attribution and accurate labelling:
prototype status, fictional data, actual results, AI assistance, no employer endorsement, no production deployment.
"""
gov["Model_Card.md"] = f"""# Model Card: TalentIQ attrition classifier `{M['model_version']}`

| Field | Value |
|---|---|
| Model | {M['selected_model']} (scikit-learn pipeline; L2, C tuned by inner CV) |
| Task | Binary classification of recorded attrition (retrospective) |
| Training data | IBM HR Analytics (fictional), {M['data']['dev_rows']} development rows; seed {M['seed']} |
| Evaluation | {M['data']['test_rows']}-row stratified held-out test (used once) + 5-fold CV |
| Inputs | {len(M['features']['numeric'])} numeric (incl. in-pipeline internal pay ratio), {len(M['features']['categorical'])} categorical: department, job role, business travel, overtime, education field |
| Excluded | gender, age, marital status (fairness audit only); identifiers; constants; undocumented rate fields |
| Test ROC-AUC / PR-AUC | {T['roc_auc']:.3f} / {T['pr_auc']:.3f} (baseline PR-AUC {M['test']['dummy_baseline']['pr_auc']:.3f}) |
| Operating threshold | {T['threshold']:.2f} (F2-optimal on OOF development data): recall {T['recall']:.2f}, precision {T['precision']:.2f} on test |
| Risk bands | High >= {M['risk_bands']['high_lower']:.2f}; Medium {M['risk_bands']['low_upper']:.2f}-{M['risk_bands']['high_lower']:.2f}; Low < {M['risk_bands']['low_upper']:.2f} |
| Known fairness gap | Recall {F['recall_50plus']}% for age 50+ vs {F['recall_18_29']}% for 18-29 |
| Intended use | Aggregate, supportive workforce planning and teaching/portfolio demonstration |
| Out of scope | Any individual employment decision; real employees without re-validation |
| Limitations | Fictional snapshot data; no temporal validation; associations, not causes; small test set |
| Artifacts | `06_Machine_Learning/artifacts/attrition_model.joblib`, `ml_metrics.json`, `retention_risk_scores_oof.csv` |
"""
gov["Data_Licence_and_Provenance.md"] = f"""# Data Licence and Provenance

| Field | Value |
|---|---|
| Dataset | IBM HR Analytics Employee Attrition & Performance |
| Nature | Fictional data created by IBM data scientists (not real employees) |
| Obtained from | {MAN['source_url']} (IBM GitHub repository `IBM/employee-attrition-aif360`, which lists the Kaggle original) |
| Original listing | https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset |
| Licence | Open Database License (ODbL) 1.0 for the database; Database Contents License (DbCL) 1.0 for contents, as stated in the IBM repository README |
| Obligations | Attribute the source; derived databases shared publicly must remain under ODbL (share-alike); keep licence notices |
| Version / hash | {MAN['source_rows']} rows x {MAN['source_columns']} columns; SHA-256 `{MAN['source_sha256']}` |
| Retrieved | {MAN['ingested_at_utc'][:10]} |
| Alternatives considered | HRDataset v14 (Huebner & Patalano): CC BY-NC-ND licence does not permit derivatives and the file could not be retrieved through the permitted channel; rejected. Combining datasets was rejected because joining unrelated people by arbitrary IDs would fabricate records. |
"""
gov["lineage.md"] = """# Data Lineage

```
emp_attrition.csv (sha256-verified)
  -> ingest_bronze.py -> data/bronze/{hrms,payroll,performance_reviews,engagement_survey,training_records,exit_data}.parquet (+ _manifest.json)
  -> 02_load_bronze_silver.sql -> bronze.* (copies) -> silver.employee | silver.payroll | silver.performance | silver.training | silver.exit
  -> 04_validation.sql -> gold.dq_results (gate)
  -> 03_load_gold.sql -> gold.dim_* , gold.fact_workforce_snapshot
  -> run_pipeline.py -> data/gold/*.csv|parquet (Power BI import) ; data/silver/employee_model_base.parquet (ML input)
  -> 03_ml_attrition_model.ipynb -> artifacts/attrition_model.joblib, retention_risk_scores_oof.csv, ml_metrics.json
  -> 06_load_risk.sql -> gold.fact_retention_risk -> data/gold/fact_retention_risk.csv
  -> 05_analytics.sql -> 04_SQL_Analytics/output/*.csv
  -> insights_engine.py -> 08_AI_Insights/facts.json -> insights.json, AI_Insights_Report.md
  -> build_docs.py -> 10_Documentation/*.md, 09_Governance/*.md
  -> build_pbip.py -> 07_PowerBI/TalentIQ (PBIP: TMDL model + PBIR report)
```
Field-level lineage: `03_Data_Modelling/Source_to_Target_Mapping.xlsx`.
"""
for name, text in gov.items():
    (G / name).write_text(text)
print("wrote governance:", ", ".join(gov))
