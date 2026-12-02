# D09 ML Evaluation Report | TalentIQ

Notebook: `06_Machine_Learning/03_ml_attrition_model.ipynb` (executed). Metrics: `06_Machine_Learning/ml_metrics.json`. Model: `artifacts/attrition_model.joblib` (version `talentiq-attrition-1.0.0`).

## 1. What the model is, and is not
A **retrospective classifier**: it learns which profiles resemble employees recorded as leavers in one undated snapshot. It is **not** a validated
forecast of future resignations, because the data has no time ordering. Scores support aggregate, supportive workforce planning only.

## 2. Method
- **Split first:** stratified 80/20 split (seed 42): 1176 development rows, 294 held-out test rows (47 leavers). The test set was used once.
- **Leakage controls:** all preprocessing (scaling, one-hot encoding, internal pay ratio medians) sits inside sklearn pipelines fitted on training folds only.
  The target is the only exit field; identifiers, constants and undocumented rate fields are excluded.
- **Protected attributes excluded:** gender, age and marital status are not model inputs; they are used only to audit fairness.
- **Model selection:** 5-fold stratified CV on development data, primary metric PR-AUC (imbalanced target). Logistic regression C tuned by an inner grid search.
- **Threshold selection:** on out-of-fold development predictions, never on test. F2 (recall-weighted) chosen because the intended action is a supportive conversation, where missing a leaver costs more than an extra check-in.

## 3. Candidate comparison (5-fold CV, development set)
| model                        |   ROC-AUC |    sd |   PR-AUC |   sd  |   Brier |
|:-----------------------------|----------:|------:|---------:|------:|--------:|
| Dummy (prior)                |     0.5   | 0     |    0.162 | 0     |   0.136 |
| Logistic regression          |     0.839 | 0.024 |    0.646 | 0.054 |   0.091 |
| Random forest                |     0.812 | 0.03  |    0.571 | 0.058 |   0.105 |
| Gradient boosting (LightGBM) |     0.829 | 0.038 |    0.617 | 0.062 |   0.096 |

**Selected: Logistic regression.** Best mean PR-AUC and Brier score, and directly interpretable for HR stakeholders. The tree models did not justify their extra complexity on 1,176 rows.

## 4. Held-out test results (n = 294, 47 leavers)
| Metric | Model | Dummy baseline |
|---|---|---|
| ROC-AUC | 0.804 (bootstrap 95% CI 0.725-0.874) | 0.500 |
| PR-AUC | 0.592 (95% CI 0.452-0.713) | 0.160 |
| Brier score | 0.098 | 0.134 |
| Accuracy | see below | 0.840 (always predict "stay") |

| Operating point       |   Threshold |   Precision |   Recall |    F1 |   Accuracy |   TP |   FP |   FN |   TN |
|:----------------------|------------:|------------:|---------:|------:|-----------:|-----:|-----:|-----:|-----:|
| F2-optimal (selected) |         0.2 |       0.411 |    0.638 | 0.5   |      0.796 |   30 |   43 |   17 |  204 |
| F1-optimal            |         0.3 |       0.545 |    0.511 | 0.527 |      0.854 |   24 |   20 |   23 |  227 |
| Default 0.5           |         0.5 |       0.682 |    0.319 | 0.435 |      0.867 |   15 |    7 |   32 |  240 |

Accuracy is reported but not used for selection: predicting "everyone stays" already scores 84.0%.
Test ROC-AUC (0.804) is below the CV mean (0.839); the bootstrap interval shows how much a 294-row test set varies.

![Evaluation](../06_Machine_Learning/figures/01_evaluation.png)

## 5. Calibration
Calibration is close to the diagonal overall. In out-of-fold octiles across all employees, the model slightly over-predicts in the middle range
(mean predicted 17% vs 12% observed; 29% vs 25%) and slightly under-predicts in the top octile (60% vs 66%).
Because the model is unweighted logistic regression, probabilities are interpretable as approximate likelihoods. Back-testing the bands (section 6)
confirms that mean predicted risk and observed attrition agree within each band.

## 6. Retention risk scoring
Every employee receives an **out-of-fold** probability (5-fold CV on all 1,470 rows), so no one is scored by a model trained on their own record.
Bands use the two thresholds chosen on development data: **High >= 0.30** (F1-optimal), **Medium 0.20-0.30**
(F2 operating threshold), **Low < 0.20**. Out-of-fold ROC-AUC across all employees: 0.832.

| risk_band   |   employees |   observed_leavers |   observed_rate |   mean_probability |   share_of_all_leavers |
|:------------|------------:|-------------------:|----------------:|-------------------:|-----------------------:|
| Low         |        1069 |                 68 |             6.4 |                6.1 |                   28.7 |
| Medium      |         135 |                 29 |            21.5 |               24.5 |                   12.2 |
| High        |         266 |                140 |            52.6 |               51.7 |                   59.1 |

An earlier banding used the 16.1% base rate as the Low/Medium cut-off; with the 0.20 threshold the Medium band held only 69 people, so it was replaced (recorded in the notebook).

## 7. Explainability
Permutation importance on the held-out test set (drop in PR-AUC over 30 shuffles):

| feature                    |   importance_mean |   importance_sd |
|:---------------------------|------------------:|----------------:|
| overtime                   |            0.238  |          0.0303 |
| monthly_income             |            0.0847 |          0.0355 |
| job_satisfaction           |            0.0811 |          0.0206 |
| total_working_years        |            0.0787 |          0.0355 |
| num_companies_worked       |            0.0637 |          0.0139 |
| years_since_last_promotion |            0.0502 |          0.0241 |
| environment_satisfaction   |            0.0441 |          0.0275 |
| stock_option_level         |            0.0408 |          0.0205 |
| job_involvement            |            0.0403 |          0.0199 |
| distance_from_home         |            0.033  |          0.0193 |

![Importance](../06_Machine_Learning/figures/02_permutation_importance.png)

Logistic coefficients (`logistic_coefficients.csv`) are on standardised features and conditional on all other inputs. Correlated inputs (income, job level,
total working years) split their effect, so a single coefficient (for example a positive income coefficient once level and role are held constant) must not be read in isolation.

## 8. Fairness audit (out-of-fold, all employees, threshold 0.2)
| attribute      | group    |   n |   leavers |   observed_rate |   selection_rate |   recall_tpr |   fpr |   roc_auc | small_sample_flag   |
|:---------------|:---------|----:|----------:|----------------:|-----------------:|-------------:|------:|----------:|:--------------------|
| gender         | Female   | 588 |        87 |           0.148 |            0.282 |        0.747 | 0.202 |     0.826 | False               |
| gender         | Male     | 882 |       150 |           0.17  |            0.266 |        0.693 | 0.179 |     0.839 | False               |
| age_band       | 18-29    | 326 |        91 |           0.279 |            0.42  |        0.835 | 0.26  |     0.864 | False               |
| age_band       | 30-39    | 622 |        89 |           0.143 |            0.257 |        0.708 | 0.182 |     0.835 | False               |
| age_band       | 40-49    | 349 |        34 |           0.097 |            0.206 |        0.588 | 0.165 |     0.769 | False               |
| age_band       | 50+      | 173 |        23 |           0.133 |            0.185 |        0.435 | 0.147 |     0.734 | True                |
| marital_status | Divorced | 327 |        33 |           0.101 |            0.193 |        0.788 | 0.126 |     0.896 | False               |
| marital_status | Married  | 673 |        84 |           0.125 |            0.241 |        0.583 | 0.192 |     0.741 | False               |
| marital_status | Single   | 470 |       120 |           0.255 |            0.374 |        0.783 | 0.234 |     0.864 | False               |

- Excluding protected attributes costs little: CV PR-AUC 0.646 without versus 0.663 with them.
- Gender: recall 75% (female) vs 69% (male); false positive rates within 3 points.
- **Age: material gap.** Recall is 44% for 50+ (only 23 leavers) versus 84% for 18-29. The model under-detects older leavers, largely because
  tenure and level proxies associate risk with early career. Mitigation: never use the score to decide who receives support; review age-band recall at every retrain.
- Investigation (notebook 04): leavers aged 50+ differ from younger leavers on the model's strongest signals (see tables below), so they receive lower predicted risk.
  Using age or age-specific thresholds was rejected; lowering the global threshold raises 50+ recall only at a large cost in false positives.

| age_band   |   employees |   leavers |   observed_rate |   mean_predicted |   recall |   recall_ci_low |   recall_ci_high |   fpr |   roc_auc |   brier |
|:-----------|------------:|----------:|----------------:|-----------------:|---------:|----------------:|-----------------:|------:|----------:|--------:|
| 18-29      |         326 |        91 |           0.279 |            0.239 |    0.835 |           0.758 |            0.912 | 0.26  |     0.864 |  0.13   |
| 30-39      |         622 |        89 |           0.143 |            0.152 |    0.708 |           0.607 |            0.798 | 0.182 |     0.835 |  0.0839 |
| 40-49      |         349 |        34 |           0.097 |            0.127 |    0.588 |           0.412 |            0.735 | 0.165 |     0.769 |  0.0736 |
| 50+        |         173 |        23 |           0.133 |            0.112 |    0.435 |           0.261 |            0.652 | 0.147 |     0.734 |  0.1018 |

Leaver profile, 50+ vs under 50:

| group       |   n |   overtime_pct |   median_tenure |   median_total_years |   level1_pct |   median_income |   job_sat |   mean_risk |   flagged_pct |
|:------------|----:|---------------:|----------------:|---------------------:|-------------:|----------------:|----------:|------------:|--------------:|
| 50+ leavers |  23 |          56.52 |               6 |                   15 |        30.43 |            6796 |      2.78 |        0.26 |         43.48 |
| <50 leavers | 214 |          53.27 |               3 |                    6 |        63.55 |            3007 |      2.43 |        0.42 |         74.3  |

Global threshold trade-off:

|   global_threshold |   flag_rate_all |   recall_all |   recall_50plus |   recall_18_29 |   fpr_all |
|-------------------:|----------------:|-------------:|----------------:|---------------:|----------:|
|               0.1  |           0.441 |        0.831 |           0.609 |          0.923 |     0.367 |
|               0.15 |           0.343 |        0.772 |           0.522 |          0.857 |     0.26  |
|               0.2  |           0.273 |        0.713 |           0.435 |          0.835 |     0.188 |
|               0.25 |           0.218 |        0.667 |           0.304 |          0.791 |     0.132 |
|               0.3  |           0.181 |        0.591 |           0.304 |          0.714 |     0.102 |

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

**Data note.** All results use the IBM HR Analytics Employee Attrition & Performance dataset: a *fictional* dataset created by IBM data scientists (1,470 employees, 35 fields, one undated snapshot), licensed ODbL 1.0 / DbCL 1.0. It is not real employee data, and no confidential employer data was used.
