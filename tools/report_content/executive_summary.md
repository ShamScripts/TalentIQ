# Executive Summary {-}

TalentIQ is a workforce intelligence platform built for Project Brief 9, which asks two questions: **which employees are likely to leave, and what actions can prevent it?** It answers the first at segment level with a validated, explainable model, and the second with evidence-linked actions to test. The guiding principle is that predictive analytics should help organisations understand and support their employees, not simply predict who might leave.

**What was built.** IBM's fictional HR Analytics dataset (1,470 employees, one undated snapshot) is ingested with SHA-256 verification into a Bronze, Silver and Gold pipeline in DuckDB and Parquet. A star-schema warehouse (6 dimensions, 2 facts) is protected by 28 automated data-quality checks (27 pass, 1 informational, 0 fail). On top of it sit SQL analytics, executed notebooks, an attrition-risk model with a fairness audit, a CHRO dashboard in Power BI, and a Streamlit web application with a guarded workforce assistant. All of them read the same governed warehouse, and every reported figure is reproduced by code and re-checked by 71 automated tests on Linux and Windows.

**What the data shows (associations, not causes).**

* 237 of 1,470 employees (16.1%, a snapshot proportion, not annual turnover) are recorded as leavers.
* Attrition concentrates early: 34.9% among employees with 0 to 1 years at the company and 26.3% at job level 1.
* Overtime is the strongest single signal: 30.5% attrition with overtime against 10.4% without. Entry-level staff in their first two years who work overtime: 40 of 65 left (61.5%).
* By role, Sales Representatives (39.8%) and Laboratory Technicians (23.9%) show the highest rates.

**How well the model performs.** Logistic regression was selected over a dummy baseline, random forest and LightGBM by cross-validated PR-AUC. On a held-out test set used once, it reaches ROC-AUC 0.804 (95% CI 0.72 to 0.87) and PR-AUC 0.592 against a baseline of 0.160. The High risk band holds 18.1% of employees and 59% of leavers, with 52.6% observed attrition. Protected attributes are excluded from the inputs; the audit shows lower recall for employees aged 50 and over (44% against 84% for ages 18 to 29), which is disclosed rather than hidden.

**What is recommended.** A workload review for early-tenure, entry-level staff on sustained overtime; a stronger first-year experience; career paths and a level-1 pay review for Sales Representatives and Laboratory Technicians; and governed use of risk scores for supportive conversations only. Each is a hypothesis to test against a comparison group, not a measured effect.

**Limitations.** The data is fictional and a single snapshot, so the findings are associations rather than causes, and annual turnover and trends cannot be measured. Training outcomes are not observed in the data; the training-effectiveness KPI is therefore demonstrated on a clearly labelled synthetic module.
