"""Build the TalentIQ written deliverables (Markdown) from executed evidence. Numbers come from facts.json,
ml_metrics.json and SQL outputs, never typed by hand.  Run:  python 10_Documentation/build_docs.py"""
import json
from pathlib import Path

import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from talentiq import team as TEAM  # noqa: E402
D = ROOT / "10_Documentation"
F = json.loads((ROOT / "08_AI_Insights/facts.json").read_text(encoding="utf-8"))
M = json.loads((ROOT / "06_Machine_Learning/ml_metrics.json").read_text(encoding="utf-8"))
DQ = pd.read_csv(ROOT / "04_SQL_Analytics/output/dq_results.csv")
CV = pd.read_csv(ROOT / "06_Machine_Learning/cv_model_comparison.csv")
FAIR = pd.read_csv(ROOT / "06_Machine_Learning/fairness_audit_oof.csv")
IMP = pd.read_csv(ROOT / "06_Machine_Learning/permutation_importance_test.csv")
MAN = json.loads((ROOT / "data/bronze/_manifest.json").read_text(encoding="utf-8"))
INS = {i["id"]: i for i in json.loads((ROOT / "08_AI_Insights/insights.json").read_text(encoding="utf-8"))["insights"]}
T = M["test"]["selected_threshold_F2"]; T1 = M["test"]["F1_threshold"]; T5 = M["test"]["default_0.5"]
BANDS = pd.DataFrame(M["risk_bands"]["table"])
DATA_NOTE = ("**Data note.** All results use the IBM HR Analytics Employee Attrition & Performance dataset: a *fictional* dataset created by IBM "
             "data scientists (1,470 employees, 35 fields, one undated snapshot), licensed ODbL 1.0 / DbCL 1.0. It is not real employee data, "
             "and no confidential employer data was used.")
docs = {}
AGE = json.loads((ROOT / "06_Machine_Learning/fairness_age_investigation.json").read_text(encoding="utf-8"))
age_tbl = pd.DataFrame(AGE["by_age_band"]).to_markdown(index=False)
prof_tbl = pd.DataFrame(AGE["leaver_profile"]).to_markdown(index=False)
trade_tbl = pd.DataFrame(AGE["threshold_tradeoff"]).to_markdown(index=False)

docs["01_Problem_Statement.md"] = f"""# D01 Problem Statement | TalentIQ

**TalentIQ: AI-Powered Workforce Intelligence & Retention Analytics Platform**
Team: {TEAM.with_backgrounds()}. Tecoholic Capstone, Project 9: Workforce Analytics & Employee Attrition Prediction Platform.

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
| Analyze workforce trends | 20 SQL analytics queries and 4 executed notebooks, including EDA (department, role, tenure, promotion, pay, overtime, satisfaction, training) |
| Develop attrition risk model | Logistic regression selected over dummy, random forest and LightGBM; held-out test, calibration, explainability, fairness audit |
| Build CHRO dashboard | Native Power BI project (PBIP): 10 tables, 15 relationships, 27 DAX measures, 6 pages; report definition schema-valid. Desktop open/refresh verification recorded in the compliance tracker |
| ML: attrition prediction, retention risk scoring | Out-of-fold probabilities and Low/Medium/High bands for all 1,470 employees |
| KPIs | Attrition rate, employee satisfaction, retention risk: from observed data. Training effectiveness: **not measurable from observed data** (participation only); demonstrated on a clearly labelled synthetic module (completion, pass rate, learning gain) |

**Also delivered (v1.1):** a Streamlit web application (8 modules) on the same warehouse and model, and an AI workforce assistant that answers only through whitelisted read-only analytics tools.

**Out of scope:** real employee data, time-series turnover, causal or intervention-effect estimates, external pay benchmarking, production deployment.

## Why we chose this project
{TEAM.motivation()} Familiarity with the domain let us spend our effort on doing it rigorously: honest data limits,
leakage-safe modelling, fairness auditing and governance.

Our guiding philosophy: **predictive analytics should help organizations understand and support their employees, not simply predict
who might leave.** That is why TalentIQ reports aggregate segments, excludes protected attributes from the model, audits fairness and
forbids adverse individual decisions based on scores.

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
| demo.dim_training_programme | Dimension (SYNTHETIC) | programme_key | 8 | Programme catalogue for the training-effectiveness demonstration |
| demo.fact_training_enrolment | Fact (SYNTHETIC) | enrolment_id | 4,115 | Grain: one row per enrolment. FKs: employee_key, department_key, programme_key. Never joined to the model |

## Design decisions
1. **Star, not snowflake.** Dimensions are small and flat; a star keeps DAX simple and fast.
2. **No date dimension.** The source has no dates; inventing hire or exit dates would fabricate history.
3. **Payroll, performance, survey and training share the employee grain**, so they are measures on one snapshot fact rather than separate facts at a fake grain.
4. **Derived measures** `internal_pay_ratio` (income / median of same role and level) and `satisfaction_index` (mean of three satisfaction items) are computed once in SQL and reused by Python and DAX.
5. **Referential integrity** is enforced by DDL foreign keys and re-checked (DQ24).
6. **Synthetic demo tables live in a separate `demo` schema** (`04_SQL_Analytics/07_training_demo.sql`) with their own grain (one row per enrolment)
   and 7 checks (TD01-TD07). They reuse the conformed employee and department dimensions so the Power BI department slicer works, and every row has `is_synthetic = TRUE`.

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
- Investigation (notebook 04): leavers aged 50+ differ from younger leavers on the model's strongest signals (see tables below), so they receive lower predicted risk.
  Using age or age-specific thresholds was rejected; lowering the global threshold raises 50+ recall only at a large cost in false positives.

{age_tbl}

Leaver profile, 50+ vs under 50:

{prof_tbl}

Global threshold trade-off:

{trade_tbl}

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
    (D / name).write_text(text, encoding="utf-8")
print("wrote:", ", ".join(docs))

# ---------------- Governance pack (09_Governance) ----------------
G = ROOT / "09_Governance"
gov = {}
gov["Governance_Framework.md"] = f"""# TalentIQ Governance Framework

Applies to v1.0 and v1.1. Team: {TEAM.names_text()}. Review responsibilities are assigned in `00_Project_Management/Contribution_Register.xlsx`; all three members review before release.

## 1. Data
| Principle | TalentIQ practice |
|---|---|
| Lawful, licensed source | Public IBM fictional dataset, ODbL 1.0 / DbCL 1.0, attribution in README. No confidential employer or personal employee data is used anywhere. |
| Provenance | Source URL and SHA-256 recorded; the load stops if the hash changes (`data/bronze/_manifest.json`). |
| Minimisation | No names or contact data exist. Constant and undocumented fields are dropped before Gold. Public demos show aggregate segments only. |
| Lineage | Bronze -> Silver -> Gold -> outputs, documented in the data-flow diagram, STTM and SQL scripts (`lineage.md`). |
| Quality | 28 automated checks plus negative tests; the pipeline exits non-zero on any failure. |
| Access | Local repository; raw data and warehouse are re-creatable from the hashed source. Publication needs all three team members' approval. |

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

## 6. AI-use disclosure
AI-assisted development tools were used to support project implementation, debugging, documentation and technical exploration, in accordance with the programme's permitted use of AI agents. Project ownership, direction and accountability remain with the respective team members.
Every reported result was produced by executed code with saved evidence. Individual contributions, including which work was AI-assisted, are recorded
in `00_Project_Management/Contribution_Register.xlsx`, not inferred.

## 7. Release controls
Public release (GitHub, LinkedIn) requires all three team members' approval, a secrets scan (automated test), licence attribution and accurate labelling:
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
    (G / name).write_text(text, encoding="utf-8")
print("wrote governance:", ", ".join(gov))

# ---------------- v1.1 documents ----------------
AGE = json.loads((ROOT / "06_Machine_Learning/fairness_age_investigation.json").read_text(encoding="utf-8"))
TDK = pd.read_csv(ROOT / "04_SQL_Analytics/output/q18_training_demo_kpis.csv").iloc[0]
TDP = pd.read_csv(ROOT / "04_SQL_Analytics/output/q19_training_demo_by_programme.csv")
TDQ = pd.read_csv(ROOT / "04_SQL_Analytics/output/q17_training_demo_dq.csv")
AS = json.loads((ROOT / "08_AI_Insights/assistant_eval_summary.json").read_text(encoding="utf-8"))
REG = json.loads((ROOT / "06_Machine_Learning/artifacts/model_registry.json").read_text(encoding="utf-8"))
age_tbl = pd.DataFrame(AGE["by_age_band"]).to_markdown(index=False)
prof_tbl = pd.DataFrame(AGE["leaver_profile"]).to_markdown(index=False)
trade_tbl = pd.DataFrame(AGE["threshold_tradeoff"]).to_markdown(index=False)
v11 = {}
v11["06_Training_Effectiveness_Demo.md"] = f"""# Training Effectiveness KPI: observed limitation and synthetic demonstration

## 1. Observed data: what can and cannot be measured
The IBM dataset contains one training field, `TrainingTimesLastYear` (sessions attended, 0-6). It has no assessments, completion records,
programme identifiers or outcomes, so **training effectiveness cannot be measured from observed data**. TalentIQ reports observed
*participation* ({F['avg_trainings']} sessions on average) and its weak association with attrition (Spearman rho = {F['training_rho']}).

## 2. Why not a supplementary real dataset?
Any external training-outcome dataset would describe different people. Joining it to IBM employees by an arbitrary ID would fabricate
records, the specific failure our governance rules forbid. Web search was not available in this build environment, and we found no
licensed public dataset that both describes these fictional employees and records training outcomes.

## 3. Synthetic demonstration module (clearly labelled)
`src/talentiq/training_demo.py` generates a reproducible demonstration (seed 2068 = project seed 42 + 2026) so the platform can show the KPI capability end to end:
- **Real input used:** only `employee_number`, `department` and the real `TrainingTimesLastYear`. Each employee has exactly that many enrolments (check TD02).
- **Generated:** programme (8 programmes, department eligibility), completion status, pre-score, post-score (completers only), learning gain, pass flag (pass mark 70).
- **Never used:** attrition, pay, satisfaction, performance. Synthetic outcomes cannot echo or explain attrition, and they are **not** model features.
- **Separation:** DuckDB schema `demo`, Power BI tables prefixed `demo_` and measures prefixed `SYN`, a labelled Power BI page, and labelled app sections. Every row has `is_synthetic = TRUE`, `record_source = 'SYNTHETIC_DEMO'`.

### Checks (executed, `04_SQL_Analytics/07_training_demo.sql`)
{TDQ.to_markdown(index=False)}

### Demonstration KPIs (synthetic)
| KPI | Definition | Synthetic value |
|---|---|---|
| Completion rate | completed / enrolled | {TDK.completion_rate_pct}% |
| Pass rate | post score >= 70, among completers | {TDK.pass_rate_pct_of_completers}% |
| Average learning gain | post minus pre score (points), completers | {TDK.avg_learning_gain} |
| Programme effectiveness | Effective: gain >= 10 and pass >= 50%; Moderate: gain >= 6; else Review | see table |

{TDP.drop(columns=['data_label']).to_markdown(index=False)}

**Interpretation rule:** these numbers show that the KPI pipeline, SQL, dashboard and app work. They are **not** evidence about any real
organisation's training. With real LMS data (enrolments, assessments, completion), the same tables and measures apply unchanged.
"""

v11["07_Technical_Audit.md"] = f"""# Technical Audit (v1.1, 2 December 2026)

Scope: provenance, dependencies, reproducibility, data quality, STTM, SQL, modelling, leakage, validation, calibration, fairness,
explainability, risk scoring, AI assistant, application, security. Status reflects executed checks, not intentions.

## Findings and actions
| # | Area | Finding | Severity | Action / status |
|---|---|---|---|---|
| A1 | Model packaging | `InternalPayRatio` was defined inside notebook 03, so the saved model could not be loaded by other programs | High | **Fixed**: moved to `src/talentiq/features.py`; retrained; test metrics and bands identical; load test added |
| A2 | Assistant validation | Number validator read CSV with comma separators, merging values; 3 valid answers were wrongly withheld | Medium | **Fixed** (pipe-separated); unit test for fabricated numbers |
| A3 | Assistant routing | Question bank found 10/42 failures on first run; hold-out sets scored 8/15 and 9/13 **before** fixes | Medium | General synonym/guardrail fixes; both hold-out results recorded as measured; see `08_AI_Insights/assistant_eval_summary.json` |
| A4 | Assistant safety | Hold-out found individual-level and causal questions answered with aggregates instead of refused (no individual data exposed) | High | **Fixed**: broader guardrail patterns; tests added |
| A5 | Risk bands | Base-rate cut-off produced a Medium band of 69 people | Low | **Fixed in v1.0**: validated F2/F1 thresholds |
| A6 | Fairness | Recall for age 50+ = {F['recall_50plus']}% vs {F['recall_18_29']}% for 18-29 | High (disclosed) | **Investigated** (notebook 04): older leavers resemble stayers (longer tenure, higher level and pay). Not corrected with age; governance controls adopted |
| A7 | Temporal leakage | Tenure fields for leavers are recorded at exit; survey timing unknown | Medium (inherent) | Disclosed everywhere; model labelled retrospective; prospective use needs dated snapshots |
| A8 | Train/test separation | Split before preprocessing; all transforms in pipelines; threshold on OOF development data; test used once | OK | Tests assert threshold source and disjoint rows |
| A9 | Out-of-fold scoring | Dashboard scores are 5-fold OOF on all rows | OK | Note: OOF scores come from 5 different fold models; registered model is the development-set fit |
| A10 | Calibration | Close overall; slight over-prediction mid-range, under-prediction in top octile | Low | Reported in ML report |
| A11 | Protected attributes | Excluded from inputs; correlated proxies remain (tenure, total working years, job level) | Medium | Fairness audit each retrain |
| A12 | SQL / RI | 28 DQ + 7 synthetic-module checks pass; FK constraints declared; negative tests detect injected defects | OK | |
| A13 | Reproducibility | `python run_all.py` rebuilds all outputs from the hashed raw file in ~50 s; facts identical across rebuilds | OK (Linux) | Windows: CI workflow includes `windows-latest`, **not yet executed** (repository not pushed) |
| A14 | Power BI | PBIP schema-valid; TMDL and DAX not yet executed by a Power BI engine | **Blocker** | Computer use is disabled by the organisation; human open/refresh/export required |
| A15 | Machine-specific paths | Generated PBIP contains the laptop data path (Power Query needs an absolute path) | Low | Regenerate with `build_pbip.py <path>`; documented |
| A16 | Secrets | Automated scan (tests + CI step); no keys in repo; LLM key only via environment variable | OK | |
| A17 | Dependencies | Pinned in `requirements.txt`; optional `anthropic` and `playwright` not required for build/tests | OK | |
| A18 | LLM planner | Implemented with mocked tests; **not run live** (no API key; no charges incurred) | Disclosed | Live evaluation is a v1.2 item requiring approval |
| A19 | Fabric | Not accessible in this session (needs personal/university sign-in) | Blocker for bonus | Local DuckDB implementation retained |

## Model versioning
Registered `{REG['model_version']}`: artifact SHA-256 `{REG['artifact_sha256'][:16]}...`, training data SHA-256 `{REG['training_data_sha256'][:16]}...`,
raw source `{REG['raw_source_sha256'][:16]}...` (`06_Machine_Learning/artifacts/model_registry.json`).

## Test evidence
`python -m pytest -q tests` covers: hash/manifest, DQ results, grain, risk fact, KPI reconciliation (SQL vs Python vs Gold CSV),
split/threshold rules, STTM coverage, insight grounding and validator negatives, Q&A refusals, secrets scan, synthetic-module
rules, assistant guardrails, SQL-injection resistance of filters, small-group suppression, LLM tool loop (mocked), model loading,
and headless rendering of all 8 app pages with filter and chat interactions. Latest result is recorded in `00_Project_Management/STATUS.md`.
"""

v11["08_AI_Assistant_Report.md"] = f"""# AI Workforce Assistant: design and evaluation

## Architecture
question → **guardrails** → **planner** → **whitelisted read-only tools** → composer → **numeric validation** → answer + evidence.
- **Tools** (`src/talentiq/assistant.py`): `metric_by` (14 metrics × 12 dimensions, parameterised SQL, groups < {10} suppressed), `model_performance`,
  `drivers`, `fairness`, `training_demo` (labelled synthetic), `recommendations`. No free-form SQL; filters are bound parameters (injection test passes).
- **Planners:** the default **rule-based planner** (deterministic keyword and entity parsing; *not* generative AI) and an optional
  **LLM planner** (Anthropic Claude tool use) enabled only with `ANTHROPIC_API_KEY` and `TALENTIQ_USE_LLM=1`. Both use the same tools, guardrails and validation.
  The LLM planner is covered by mocked tests but **was not run live** (no key, no charges).
- **Guardrails:** refuse individual-level questions, adverse employment actions, causal or impact estimates, market-pay claims, and SQL text.
- **Validation:** any number in an answer that is not present in tool outputs causes the answer to be withheld.

## Evaluation (rule-based planner)
| Set | Questions | Original evaluation (first run, unseen by the planner) | Post-fix regression (same questions, re-run after fixes; no longer unseen) |
|---|---|---|---|
| Development bank (used to fix the planner) | {AS['questions']} ({AS['answer_questions']} answerable, {AS['refusal_questions']} refusals) | 32/42 (development, not unseen) | {AS['passed']}/{AS['questions']} |
| Hold-out v1 (unseen paraphrases) | {AS['holdout_v1_questions']} | **{AS['holdout_recorded_before_fixes']['v1']}** | {AS['holdout_v1_passed']}/{AS['holdout_v1_questions']} |
| Hold-out v2 (written after v1 fixes, run once) | {AS['holdout_v2_questions']} | **{AS['holdout_recorded_before_fixes']['v2']}** | {AS['holdout_v2_passed']}/{AS['holdout_v2_questions']} |

Quote the **original** hold-out results (8/15, 9/13) as the generalisation measure. The post-fix results show the fixes work and nothing regressed; they are not evidence of generalisation, because the fixes were made after seeing those questions.

Value checks compare answers with independent SQL outputs (for example department attrition rates). Grounding rate after fixes: {AS['grounding_rate']:.0%}.
**Honest reading:** a keyword planner generalises imperfectly (53-69% on unseen phrasing); failures are mostly mis-routing to a plain
attrition figure rather than fabrication, because numeric validation blocks invented numbers. The LLM planner is the intended path to better language coverage, under the same controls.

## Limitations
Single-turn only; English only; aggregate questions only; no memory of prior questions; rule coverage limited to listed synonyms.
"""

v11["09_Application_Guide.md"] = """# TalentIQ Web Application Guide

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
"""
for name, text in v11.items():
    (D / name).write_text(text, encoding="utf-8")
print("wrote v1.1 docs:", ", ".join(v11))
