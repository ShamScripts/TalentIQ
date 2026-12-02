# TalentIQ: technical case study

**Problem.** Build an attrition analytics platform that is honest about its data. The only licensed, documented dataset covering most
HR source areas is IBM's fictional HR Analytics file: 1,470 employees, one undated snapshot, no training outcomes, no market pay.

**Architecture.** Python 3.13, DuckDB and Parquet in a medallion layout. A hash-gated Bronze ingestion splits the file into six logical
source extracts (disclosed as one common origin). Silver standardises and decodes; Gold is a star schema (6 dimensions, 2 facts at
employee grain, no fake date dimension). One command (`python run_all.py`) rebuilds everything, executes four notebooks and runs the tests in about 50 seconds.

**Data quality.** 28 SQL checks (reconciliation, uniqueness, completeness, allowed values, ranges, tenure consistency, referential
integrity) plus negative tests that inject defects and confirm detection: 27 pass, 0 fail, 1 informational.

**Modelling.** Split first (stratified 80/20), all preprocessing inside pipelines, including a custom transformer for internal pay
ratio fitted on training folds only. Logistic regression beat dummy, random forest and LightGBM on cross-validated PR-AUC. Held-out
ROC-AUC 0.804 (bootstrap 95% CI 0.72 to 0.87), PR-AUC 0.592 vs 0.160 baseline. Thresholds were chosen
on out-of-fold development predictions; dashboard scores are out-of-fold so no employee is scored by a model trained on them.

**Fairness.** Gender, age and marital status are excluded from inputs (cost: CV PR-AUC 0.646 vs 0.663). An
audit found recall of 44% for employees aged 50+ vs 84% for 18-29. Investigation showed older leavers resemble stayers on tenure,
level and pay. We disclosed the gap and adopted governance controls instead of using age.

**AI assistant.** Questions pass guardrails, then a planner calls whitelisted, parameterised, read-only aggregate tools; any number not
present in tool output causes the answer to be withheld. The default planner is rule-based (not generative AI). On unseen paraphrases
it scored 8/15 (53%) and 9/13 (69%) before fixes, and the evaluation records both. An optional Claude
tool-use planner is implemented and tested with a mocked client only.

**BI and product.** A Power BI project generated as code (TMDL model, PBIR report) and validated against Microsoft's schemas; a Streamlit
app with 8 modules on the same warehouse and model, covered by headless page tests.

**What I would do next.** Dated data for temporal validation and survival analysis; live LLM evaluation; Fabric deployment; monitoring.
