# D13 Business Recommendations & Future Roadmap | TalentIQ

Each recommendation is linked to evidence (insight IDs from `08_AI_Insights/AI_Insights_Report.md`). Recommendations are **hypotheses to test**, not measured effects.

## Answer to the success question
**Which employees are likely to leave?** At segment level: early-tenure, entry-level employees working overtime, particularly Sales Representatives and
Laboratory Technicians. The model places 266 employees (18.1% of the workforce) in the High band, whose observed attrition was 52.6%
(back-test) and who account for 59% of all leavers.

**What actions can prevent it?** The data shows associations, not causes, so TalentIQ proposes targeted, testable actions:

| # | Recommendation | Evidence | Owner | How to measure |
|---|---|---|---|---|
| 1 | **Workload review**: cap sustained overtime and rebalance staffing, starting with entry-level staff in their first 2 years | Employees working overtime show 30.5% attrition against 10.4% for those who do not, about 2.9 times higher (n = 416 on overtime). The highest-rate segment is entry-level staff in their first 0-2 years who work overtime: 40 of 65 left (61.5%). | CHRO, department heads | Overtime share and attrition in pilot vs comparison teams over 2 quarters |
| 2 | **First-year experience**: 30/60/90-day check-ins, buddying, early career conversations | Employees with 0-1 years at the company show 34.9% attrition (n = 215) versus 9.7% for 20+ years. Median tenure is 3 years for leavers and 6 years for stayers. Because tenure is recorded at exit for leavers, part of this pattern reflects when people leave. | HR business partners | 12-month new-joiner retention by cohort |
| 3 | **Role-focused retention for Sales Representatives and Laboratory Technicians**: career pathways and level-1 pay review | I01: Sales Representatives 39.8%, Laboratory Technicians 23.9%; I05: level 1 26.3% | Rewards, talent | Promotion rate and attrition for these roles |
| 4 | **Experience listening**: act on low work-life balance and environment scores through team-level action plans | I04: work-life balance score 1 shows 31.2% attrition | People partners | Survey movement and attrition by team |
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

**Data note.** All results use the IBM HR Analytics Employee Attrition & Performance dataset: a *fictional* dataset created by IBM data scientists (1,470 employees, 35 fields, one undated snapshot), licensed ODbL 1.0 / DbCL 1.0. It is not real employee data, and no confidential employer data was used.
