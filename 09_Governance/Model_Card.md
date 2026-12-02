# Model Card: TalentIQ attrition classifier `talentiq-attrition-1.0.0`

| Field | Value |
|---|---|
| Model | Logistic regression (scikit-learn pipeline; L2, C tuned by inner CV) |
| Task | Binary classification of recorded attrition (retrospective) |
| Training data | IBM HR Analytics (fictional), 1176 development rows; seed 42 |
| Evaluation | 294-row stratified held-out test (used once) + 5-fold CV |
| Inputs | 20 numeric (incl. in-pipeline internal pay ratio), 5 categorical: department, job role, business travel, overtime, education field |
| Excluded | gender, age, marital status (fairness audit only); identifiers; constants; undocumented rate fields |
| Test ROC-AUC / PR-AUC | 0.804 / 0.592 (baseline PR-AUC 0.160) |
| Operating threshold | 0.20 (F2-optimal on OOF development data): recall 0.64, precision 0.41 on test |
| Risk bands | High >= 0.30; Medium 0.20-0.30; Low < 0.20 |
| Known fairness gap | Recall 44% for age 50+ vs 84% for 18-29 |
| Intended use | Aggregate, supportive workforce planning and teaching/portfolio demonstration |
| Out of scope | Any individual employment decision; real employees without re-validation |
| Limitations | Fictional snapshot data; no temporal validation; associations, not causes; small test set |
| Artifacts | `06_Machine_Learning/artifacts/attrition_model.joblib`, `ml_metrics.json`, `retention_risk_scores_oof.csv` |
