# TalentIQ viva question bank (final, 4 Dec 2026)

Every number here comes from a file in the repository (source given in brackets). If a question goes beyond what is recorded, say "we did not measure that" rather than estimate. **Lead** is the suggested first responder; anyone may add. Leads follow the provisional presenter allocation and must only answer for work they performed or validated (`00_Project_Management/Contribution_Register.xlsx`).

Status words to use precisely: **verified** (executed with evidence), **partially implemented**, **pending**, **not implemented**.

## A. Problem, scope and team (Lead: Shambhavi)
1. **What problem does TalentIQ solve?** Which employees are likely to leave and what actions can prevent it. We answer "who" at segment level with a validated model, and "what" as evidence-linked actions to pilot, not promises.
2. **Why this topic if attrition prediction is common?** It combines our three perspectives (HR and AI-enabled HCM; data analytics; Siddhi's to be stated by her), and our philosophy: analytics should help organisations understand and support employees, not just predict exits.
3. **What is in scope versus beyond the brief?** All 13 mandatory deliverables; beyond the brief: Streamlit app, guarded AI assistant, external benchmarks, CI on two operating systems. Fabric is a bonus.
4. **How did you divide the work?** Answer only from the contribution register. Implementation ownership and validation are recorded separately; AI-assisted development, which the programme permits, was used under Shambhavi's direction.
5. **What is not finished?** Fabric covers the core Bronze-Silver-Gold pipeline only (no risk, benchmark or Power BI tables in Fabric; SQL-endpoint query not verified); the live LLM planner was tested locally and is weaker than the rule planner (52/75), so it is off by default; registration confirmation and members' validation entries. [`00_Project_Management/STATUS.md`]

## B. Data and provenance (Lead: Jessica)
6. **Is this real employee data?** No. IBM's fictional HR Analytics dataset: 1,470 employees, 35 fields, one undated snapshot, ODbL 1.0 / DbCL 1.0. No employer data was used. [`DATA_SOURCES.md`]
7. **How do you know the file is genuine?** Its SHA-256 matches IBM's GitHub copy byte for byte, and the pipeline stops if the hash changes. [`DATA_SOURCES.md`]
8. **Why split one file into six source systems?** To mirror the brief's HRMS, payroll, reviews, survey, training and exit sources. We disclose that they share one origin.
9. **Why not merge several HR datasets?** They describe different people; joining them on arbitrary IDs would invent employees. [`11_Dataset_Evaluation_and_Integration_Plan.md`]
10. **What are UCI Absenteeism and BLS JOLTS doing here?** Real external context only, in a separate `benchmark` schema. No IBM keys, never a model input; checks BU03 and BJ06 and a test enforce this. [`12_External_Benchmarks.md`]
11. **Can you compare IBM's 16.1% with JOLTS quits?** No. 16.1% is a snapshot share in a fictional firm; JOLTS is U.S. monthly rates. U.S. total-nonfarm quits summed to 24.2 in 2025 (an approximation of the annual rate). [`q23_jolts_annual.csv`]
12. **What did you remove from the UCI data and why?** Disease category, weight, height, BMI, drinking, smoking, children, pets, education, transport expense and disciplinary fields: data minimisation. IDs pseudonymised, age banded. [`DATA_SOURCES.md`]
13. **What is the licence position?** IBM ODbL/DbCL (derived tables shared under ODbL); UCI CC BY 4.0 with changes stated; BLS public domain, cited as source, emblem not used. Programme brief not redistributed.

## C. Engineering and data quality (Lead: Jessica)
14. **Describe the architecture.** Raw file (hash gate) to Bronze, Silver (DQ gate) and Gold star schema in DuckDB and Parquet; separate `demo` and `benchmark` schemas; consumers are SQL, notebooks, model, Power BI, Streamlit and the assistant. One command rebuilds everything: `python run_all.py`.
15. **Why DuckDB and not a server database?** 1,470 rows; an embedded engine is reproducible on any laptop and in CI. The architecture review rejected Postgres, MLflow, Airflow and a vector DB as unnecessary at this scale. [`10_Technical_Architecture_Review.md`]
16. **What do the data-quality checks cover?** 28 checks: reconciliation across layers, uniqueness, nulls, allowed values, ranges, tenure logic, referential integrity. Result 27 pass, 0 fail, 1 informational. Plus 7 synthetic-demo checks and 14 benchmark checks. [`dq_results.csv`]
17. **How do you know the checks work?** Negative tests inject defects and confirm each check fails. [`tests/test_talentiq.py`]
18. **Why no date dimension?** The source has no dates; adding one would fabricate history.
19. **What is the grain of the fact tables?** One row per employee in the snapshot (`fact_workforce_snapshot`, `fact_retention_risk`).
20. **What is a junk dimension here?** `dim_work_pattern`: the 6 combinations of overtime and business travel.
21. **Is the build reproducible?** Yes: CI rebuilds from the raw file on Ubuntu and Windows on every push and runs 71 tests; on 5 Dec a fresh clone also gave ALL STEPS OK on Linux (all outputs byte-identical) and on a Windows 11 laptop. The laptop run first exposed a test that scanned the in-repo virtual environment; we fixed the test, not the check. Data files are checked out byte-for-byte so hashes hold on Windows.
22. **Known engineering weaknesses?** Surrogate keys by `ROW_NUMBER` (unstable under incremental loads), full reloads only, dependencies pinned but not locked. [`DEPENDENCIES_AND_LIMITATIONS.md`]

## D. Analysis and findings (Lead: Siddhi)
23. **Headline findings?** Attrition 16.1% (237 of 1,470); 0-1 years tenure 34.9%; overtime 30.5% vs 10.4%; entry-level, years 0-2, overtime: 40 of 65 left (61.5%); satisfaction index 2.51 leavers vs 2.76 stayers. [`q01`-`q13` outputs]
24. **Does overtime cause attrition?** We cannot say; it is the strongest association. A pilot with a comparison group would test it.
25. **Why is first-year attrition so high?** Partly real, partly measurement: leavers' tenure is recorded at exit, which pulls them into low-tenure bands.
26. **How did you measure training effectiveness?** Not from observed data (only counts, 2.8 sessions per employee). A labelled synthetic demo (seed 2068, 4,115 enrolments) shows the KPI pipeline; it is never evidence and never in the model.
27. **Salary competitiveness?** Not measured: no market benchmark. We show internal pay position within role and level.

## E. Machine learning (Lead: Siddhi)
28. **Which model and why?** Logistic regression: best CV PR-AUC (0.646) and Brier (0.091) versus LightGBM 0.617, random forest 0.571, dummy 0.162; also interpretable. [`cv_model_comparison.csv`]
29. **Held-out results?** n = 294 (47 leavers): ROC-AUC 0.804 (95% CI 0.72 to 0.87), PR-AUC 0.592 vs 0.160 baseline; at threshold 0.20 recall 64% (30/47), precision 41%. [`ml_metrics.json`]
30. **Why PR-AUC, not accuracy?** With 16% leavers, predicting "nobody leaves" scores 84% accuracy.
31. **How did you avoid leakage?** Split before preprocessing; all transforms in pipelines fitted on training folds; internal pay ratio computed inside the pipeline; the test set used once.
32. **How was the threshold chosen?** Maximum F2 on out-of-fold development predictions (0.20); F1 alternative 0.30. Test data not used.
33. **Why exclude gender, age and marital status?** Discrimination risk; cost only 0.017 CV PR-AUC (0.663 with, 0.646 without). [`ml_metrics.json`]
34. **Is the model fair?** Gender recall gap is small (5 points). Recall for employees aged 50+ is 44% versus 84% for 18-29 (out-of-fold); disclosed and investigated, not hidden. Scores must never decide who gets support. [`fairness_age_investigation.json`]
35. **What drives risk?** Permutation importance: overtime, monthly income, job satisfaction, total working years, number of previous employers. Associations, not causes.
36. **What do the risk bands mean?** Out-of-fold probability: Low < 0.20 (1,069 staff, 6.4% observed attrition), Medium (135, 21.5%), High ≥ 0.30 (266, 52.6%; 59% of all leavers).
37. **Are these forecasts?** No: retrospective classifications of a snapshot. Forecasting needs dated data and temporal validation.
38. **Why is test ROC-AUC below CV (0.839)?** Sampling variation on 294 rows; the bootstrap interval covers the CV estimate.

## F. Power BI (Lead: Jessica)
39. **How is the report built?** A Power BI project (PBIP: TMDL model and PBIR report), 6 pages, 27 DAX measures, star-schema relationships to the Gold tables, a `DataFolder` parameter.
40. **How do you know the numbers are right?** Only claim this once verified: `tools/verify_powerbi_export.py` checks the exported PDF for headcount 1,470, leavers 237, attrition 16.1% and other KPIs, and writes `verification.json`. Until that file says `verified`, say "reconciliation pending".
41. **How do filters behave?** Department, level band, overtime and tenure band slicers (in the generator) filter through the star schema; demonstrate Department = Sales changing every card. Confirm against Jessica's final report.
42. **How is misuse prevented on the dashboard?** The executive page and the predictive-retention page carry warnings: aggregate planning only, never individual adverse decisions; the risk page shows segment-level bands.
43. **Are benchmarks in the dashboard?** Only if Jessica's optional external-context page is merged; benchmark tables have no relationships to IBM tables.

## G. App, AI and governance (Lead: Siddhi for app/assistant, Shambhavi for governance)
44. **What does the web app do?** 8 Streamlit modules on the same warehouse and model: filters, drill-downs, downloads, a hypothetical-profile explorer.
45. **Is the assistant generative AI?** No. A rule-based planner calling whitelisted read-only tools with guardrails and numeric validation. An optional LLM planner exists, off by default; tested live with a free local model it scored 52/75 (see Q55).
46. **How good is it?** Original unseen evaluation (first run, before any fix): hold-out v1 8/15 (53%), hold-out v2 9/13 (69%). That is the generalisation figure to quote. After fixes, the development bank (first run 32/42) and both hold-outs pass in full (42/42, 15/15, 13/13), but those are post-fix regression results on questions the planner was tuned on, not unseen performance. [`08_AI_Assistant_Report.md`]
47. **What is the RAG component?** Only the retrieval half of RAG is implemented and verified: answers are **extractive** (relevant passages quoted with citations); no LLM generates the text, so do not call it LLM-powered RAG. Hybrid BM25 + TF-IDF retrieval over the project documents (Siddhi, PR #2), exposed to the assistant as `search_docs`, which answers method and policy questions with citations. Recall@3: 19/20 on the development set, but **17/20 (0.85) on 20 unseen questions** written before any tuning (the previous TF-IDF scored 16/20). Quote 0.85; the development figure is optimistic because several questions echo document titles. [`rag/retrieval_eval_unseen.json`]
48. **How were AI-drafted insights controlled?** 13 insights typed Observed, Prediction or Recommendation; every number bound to a verified fact; a validator blocks untraceable numbers and causal wording.
49. **What governance controls exist?** Licensed data with hash provenance, lineage and STTM, model card, fairness audit, prohibited uses (termination, promotion, pay, discipline, surveillance), human review, aggregate use. [`Governance_Framework.md`]
50. **What would change with real employee data?** Privacy and legal assessment, employee consultation, dated data, temporal validation, monitoring (the PSI drift monitor exists), before any use.

## H. Fabric and MLOps (Lead: Shambhavi for Fabric, Siddhi for MLOps)
51. **Did you use Microsoft Fabric?** Yes, for the core pipeline. On 5 Dec the three Spark notebooks ran in a Fabric workspace on a free trial: the raw file's SHA-256 verified, 6 Bronze tables of 1,470 rows, all 5 Silver checks passed, and the Gold KPIs (1,470 / 237 / 16.12% / 2.721) matched the local warehouse exactly. One issue: `%run _common` failed until a markdown cell was removed. Not done: SQL-endpoint query, risk, demo and benchmark tables, Power BI on Fabric. [`fabric/FABRIC_RUN_LOG.md`]
52. **What is HTTP 430?** No free Spark cores on the trial capacity; the Lakehouse "Load to Tables" button also uses Spark, so it fails the same way.
53. **What MLOps exists?** Model registry with artefact hash, PSI drift monitor with configurable thresholds and an alert summary (Siddhi), CI on Ubuntu and Windows with pip-audit (no known vulnerabilities), a scheduled monitor workflow, Dockerfile (image not built). Every optional LLM call goes through one governance layer (call budget, employee-identifier guard).
54. **How is the public repository protected?** History sanitised; secret scan and a privacy test in CI; frozen-core guard (`tools/check_frozen.py`) and CODEOWNERS.
55. **Did you test a live LLM?** Yes, on 5 Dec, with a free local model (Ollama `qwen2.5:3b` on a laptop CPU; no data left the laptop, no API cost). Same question banks as the rule planner: 52/75 overall (development 29/42, hold-outs 11/15 and 10/13, documents 2/5); correct tool 41/57; exact expected number only 8/22; the numeric guard withheld 8 answers with untraceable numbers; refusals 18/18, but those come from the input guard before the model is called. Conclusion: the small local model is clearly weaker, so the rule planner stays the default. Not tuned to these questions. [`08_AI_Insights/ollama_eval/`]
56. **Is the app deployed?** Yes, publicly at https://talentiq-capstone.streamlit.app (Streamlit Community Cloud, free tier, Python 3.13, no secrets). 8/8 pages and four assistant checks were verified on the live app on 5 Dec. [`00_Project_Management/evidence/streamlit_cloud/DEPLOYMENT_LOG.md`]
57. **28 queries, 28 checks, 29 files: which is which?** 28 query output files (20 for the IBM core and synthetic module, 8 for benchmarks); 28 data-quality checks in `dq_results.csv` (27 pass, 1 info); together 29 CSV files. [`04_SQL_Analytics/README.md`]
58. **Why did a figure change from 19.1% to 19.0%?** HR attrition is 12/63 = 19.048%. The app and insights rounded twice (19.05, then 19.1); Power BI rounded once (19.0). All surfaces now round once from the exact count, half away from zero. Two other figures moved the same way (pay below median 19.0%, work-life balance level 1 31.3%). [`08_AI_Insights/insights_engine.py`]

