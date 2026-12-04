# TalentIQ | Speaker script, demo plan and viva preparation

Speaker allocation is a **provisional proposal for three presenters** (Shambhavi Jha, Jessica Thomas, Siddhi Mishra), balanced at six slides each with slides 2 and 20 shared. It mirrors `00_Project_Management/Contribution_Register.xlsx` (Presentation_Allocation sheet) and must be adjusted so each person presents work they actually performed or validated. Siddhi Mishra's background and contributions are pending, so Siddhi's allocation is provisional.

## Speaking script (provisional: six slides each)

| # | Slide | Speaker | Key line (say in your own words) |
|---|---|---|---|
| 1 | Title | Shambhavi Jha | TalentIQ is a workforce intelligence prototype built on fictional public IBM data. |
| 2 | Why we chose this project | All three | A commonly explored topic, chosen because it combines our three perspectives; each member introduces their own (Siddhi's to be confirmed). |
| 3 | Business problem | Shambhavi Jha | We answer "who" at segment level and "what actions" as testable hypotheses. |
| 4 | Scope and status | Shambhavi Jha | Mandatory tasks and their verification status; training effectiveness shown on a labelled synthetic demo. |
| 5 | Dataset | Jessica Thomas | 1,470 fictional employees, one snapshot, ODbL, hash-verified; gaps stated, not filled. |
| 6 | Architecture | Jessica Thomas | Local medallion pipeline in DuckDB with separate demo and benchmark schemas; Fabric status exactly as in `fabric/FABRIC_RUN_LOG.md` (bonus). |
| 7 | Data flow | Jessica Thomas | Trace OverTime from Bronze to the dashboard and the model. |
| 8 | Data quality | Jessica Thomas | 28 checks, 0 failures, and negative tests that prove the checks work. |
| 9 | Dimensional model | Jessica Thomas | One row per employee; no date dimension because inventing dates would fabricate history. |
| 10 | Tenure and level | Siddhi Mishra | First-year attrition is 34.9%; part of this is how tenure is recorded for leavers. |
| 11 | Workload and role | Siddhi Mishra | Overtime: 30.5% vs 10.4%; the highest segment is 61.5%. These are associations. |
| 12 | Training effectiveness | Shambhavi Jha | Observed: not measurable. Synthetic demo shows the capability; never used by the model. |
| 13 | ML method | Siddhi Mishra | Split first, pipelines, threshold on development data, test used once. |
| 14 | Evaluation | Siddhi Mishra | ROC-AUC 0.804, PR-AUC 0.592 vs 0.160; accuracy is not our selection metric. |
| 15 | Risk and explainability | Siddhi Mishra | High band observed attrition 52.6% vs 6.4% Low; overtime is the top driver. |
| 16 | Power BI | Jessica Thomas | Live demo (below). |
| 17 | AI insights and governance | Shambhavi Jha | Every AI-drafted number is machine-checked; unsupported questions are refused. |
| 18 | Web app and AI assistant | Siddhi Mishra | Same warehouse and model; assistant answers only via guarded tools; honest hold-out results. |
| 19 | Recommendations and roadmap | Shambhavi Jha | Actions to pilot; v1.1 and v2.0 scope. |
| 20 | Conclusion | All three | Understand, then support; state the limits plainly. |

## Live demo plan (4 minutes)
1. `python run_all.py` output already captured: show the "ALL STEPS OK" log and the DQ table (30 s).
2. Power BI, Executive overview: point out the KPI definitions panel; select Department = Sales and watch every card change (60 s).
3. Attrition intelligence: overtime and job role visuals (45 s).
4. Predictive retention: risk bands and back-test; read the model card text box (60 s).
5. `08_AI_Insights/AI_Insights_Report.md`: show one grounded insight and one refused question (45 s).

## Viva questions and honest answers

The full, current bank (54 questions with sources and leads) is `Viva_Question_Bank.md`; the demo sequence and allocation are in `Demo_and_Presenter_Plan.md`. The short list below is kept for quick revision.

**Data**
1. *Is this real employee data?* No. It is a fictional dataset created by IBM data scientists. We chose it because it is licensed, documented and covers most source areas in the brief; we never used employer data.
2. *Why split one file into six source systems?* To mirror the brief's source architecture and practise source-oriented modelling. We disclose that all extracts share one origin and never join unrelated datasets.
3. *Why not combine multiple datasets?* Different datasets describe different people. Joining them by arbitrary IDs would create fictional employees and invalid findings.
4. *What did the DQ checks find?* No nulls, duplicates or range violations. We found 3 constant columns and 3 undocumented rate fields, and handled both. Negative tests prove the checks catch defects.
5. *Why no date dimension?* The source has no dates. A date dimension would need invented dates.

**Analysis**
6. *Is 16.1% your annual turnover?* No. It is the share of leavers in one snapshot. Annual turnover needs dated headcount and exits.
7. *Does overtime cause attrition?* We cannot say. It is the strongest association, and a pilot with a comparison group is how we would test it.
8. *Why is attrition higher for recently promoted people?* Recent promotion overlaps with early tenure; it is a confounded pattern, not evidence that promotion causes exits.
9. *How did you measure salary competitiveness?* We did not, because there is no market benchmark. We report internal pay position within role and level instead.
10. *How did you measure training effectiveness?* Not from observed data; there are no outcomes. We report participation, and we built a clearly labelled synthetic demo to show the KPI pipeline. It is never used by the model or presented as evidence.

**Machine learning**
11. *Why logistic regression over LightGBM?* Better CV PR-AUC and Brier score on 1,176 development rows, and interpretable coefficients for HR stakeholders.
12. *How did you prevent leakage?* Split before preprocessing; all transforms inside pipelines fitted on training folds; the target is the only exit field; the internal pay ratio is recomputed inside the pipeline.
13. *Why PR-AUC?* With 16% positives, accuracy rewards predicting "everyone stays" (84%). PR-AUC focuses on finding leavers.
14. *How was the threshold chosen?* Maximum F2 on out-of-fold development predictions, because missing a leaver costs more than an extra supportive conversation. The test set was not used.
15. *Why is test ROC-AUC lower than CV?* Normal sampling variation on 294 rows; the bootstrap interval (0.72 to 0.87) covers the CV estimate.
16. *Why exclude age, gender and marital status?* Using protected characteristics in an employment risk model creates discrimination risk. Excluding them cost only 0.017 PR-AUC in CV.
17. *Is the model fair?* Gender recall is similar; recall for employees aged 50+ is much lower (44% vs 84% for 18-29). We disclose it and forbid using scores to decide who gets support.
18. *Are the scores predictions of the future?* No. They are retrospective out-of-fold classifications; future validation needs dated data.

**BI, AI and governance**
19. *How do you know the dashboard numbers are right?* The DAX measures use the same definitions as SQL, and `tools/verify_powerbi_export.py` checks the exported report against the SQL KPIs (headcount 1,470, leavers 237, 16.1%). Claim reconciliation only once `07_PowerBI/verification.json` says `verified`.
20. *Is the AI insight generation real AI?* The narratives were drafted by an AI model (Claude) from aggregate facts. Every number is bound to a verified fact and machine-checked. A template-only baseline is labelled separately.
21. *What stops misuse of risk scores?* The governance framework lists prohibited uses, requires human review and recommends aggregate use; the dashboard shows the warning on the first page.
25. *Why is the assistant rule-based?* No LLM API was approved for cost; the rule planner is deterministic and honest about it. An optional Claude tool-use planner exists under the same guardrails but was only tested with mocks.
22. *Did you use Microsoft Fabric?* Answer from `fabric/FABRIC_RUN_LOG.md` only. Verified: workspace and Lakehouse on a university account; Spark notebooks reproduce the Gold tables exactly when run locally. Cloud run limited by trial Spark capacity (HTTP 430); Warehouse T-SQL fallback prepared.
23. *What would you do with real data?* Fresh privacy, legal and fairness assessment, employee consultation, dated data, temporal validation and monitoring before any use.
24. *What did each of you contribute?* Answer only from `Contribution_Register.xlsx`, which records who built and who validated each workstream, with dates and evidence. Be explicit that implementation was AI-assisted, as the programme permits.
26. *Your team grew from two to three members. How did you divide the work?* Answer from the contribution register; do not claim work that is not recorded there.
