# TalentIQ | Speaker script and quick viva revision

**Slide-by-slide speaking points are in each slide's speaker notes** (`TalentIQ_Final_Presentation.pptx`). The slide allocation, storyline and live demo sequence are in `Project_Demonstration_Guide.md`; the full question bank (58 questions with sources) is `Viva_Question_Bank.md`. This file keeps a short list for last-minute revision.

## Viva questions and honest answers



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
22. *Why is the assistant rule-based?* No LLM API was approved for cost; the rule planner is deterministic and honest about it. An optional Claude tool-use planner exists under the same guardrails but was only tested with mocks.
23. *Did you use Microsoft Fabric?* Answer from `fabric/FABRIC_RUN_LOG.md` only. Verified: workspace and Lakehouse on a university account; Spark notebooks reproduce the Gold tables exactly when run locally. Cloud run limited by trial Spark capacity (HTTP 430); Warehouse T-SQL fallback prepared.
24. *What would you do with real data?* Fresh privacy, legal and fairness assessment, employee consultation, dated data, temporal validation and monitoring before any use.
25. *What did each of you contribute?* Answer only from `Contribution_Register.xlsx`, which records who built and who validated each workstream, with dates and evidence. Be explicit that implementation was AI-assisted, as the programme permits.
26. *Your team grew from two to three members. How did you divide the work?* Answer from the contribution register; do not claim work that is not recorded there.
27. *Is the app live?* Yes: https://talentiq-capstone.streamlit.app on Streamlit Community Cloud's free tier, with no secrets, so the assistant there is rule-based and cannot call a paid API. It may need a minute to wake. The local run is the fallback.
28. *How good is the assistant on unseen questions?* Quote the original unseen evaluation: 8/15 and 9/13 on the first run. The later 42/42, 15/15 and 13/13 are post-fix regression results, not unseen performance.
29. *Why does HR show 19.0% and not 19.1%?* 12 of 63 = 19.048%. Every surface now rounds once from the exact count (half away from zero, as Power BI does); an earlier double rounding (19.05 to 19.1) was found and fixed in the final audit.

