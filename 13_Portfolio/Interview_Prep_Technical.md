# Technical interview preparation
1. *Walk me through the pipeline.* Hash-gated Bronze, Silver typing and decoding, Gold star schema, 28 checks, one-command rebuild.
2. *How did you prevent leakage?* Split first; transforms in pipelines; custom pay-ratio transformer fit on training folds; threshold on OOF development predictions; test used once.
3. *Why logistic regression?* Best CV PR-AUC and Brier on about 1,200 rows; interpretable.
4. *Why PR-AUC?* 16% positives; "everyone stays" scores 84% accuracy.
5. *What is out-of-fold scoring and why use it?* Each employee is scored by a model that did not see them; avoids optimistic dashboard scores.
6. *Calibration?* Close overall; slight over-prediction mid-range and under-prediction at the top.
7. *Fairness finding?* Recall 44% for 50+ vs 84% for 18-29; cause and handling (no age feature, governance).
8. *Temporal leakage?* Tenure recorded at exit for leavers; hence "retrospective classification", not forecasting.
9. *How is the assistant safe?* Guardrails, whitelisted parameterised tools, small-group suppression, numeric validation; honest hold-out results.
10. *What failed along the way?* A notebook-defined transformer made the saved model unloadable; the assistant's validator mis-parsed CSV; both found by tests and fixed.
11. *How would you productionise it?* Dated snapshots, temporal validation, monitoring, Fabric or a managed warehouse, CI, access controls, DPIA.
