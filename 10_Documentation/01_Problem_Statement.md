# D01 Problem Statement | TalentIQ

**TalentIQ: AI-Powered Workforce Intelligence & Retention Analytics Platform**
Team: Shambhavi Jha (HR and AI-HCM) and Jessica Thomas (Data Analytics). Techoholic Capstone, Project 9: Workforce Analytics & Employee Attrition Prediction Platform.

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
| Analyze workforce trends | 16 SQL analytics queries and an executed EDA notebook (department, role, tenure, promotion, pay, overtime, satisfaction, training) |
| Develop attrition risk model | Logistic regression selected over dummy, random forest and LightGBM; held-out test, calibration, explainability, fairness audit |
| Build CHRO dashboard | Native Power BI project (PBIP), 5 pages, 21 DAX measures reconciled to SQL |
| ML: attrition prediction, retention risk scoring | Out-of-fold probabilities and Low/Medium/High bands for all 1,470 employees |
| KPIs | Attrition rate, employee satisfaction, retention risk: delivered. Training effectiveness: **not measurable** (no outcome data); participation reported instead |

**Out of scope for v1.0:** real employee data, time-series turnover, causal or intervention-effect estimates, external pay benchmarking, production deployment.

## Why we chose this project
We deliberately chose a familiar problem because it connects our professional domains: Shambhavi works in HR operations and AI-enabled HCM, and
Jessica in data analytics. It builds our portfolios and offers genuine learning in data engineering, modelling and responsible AI.

Our philosophy: **predictive analytics should help organizations understand and support employees, not simply predict who might leave.**
That is why TalentIQ reports aggregate segments, excludes protected attributes from the model, audits fairness and forbids adverse
individual decisions based on scores.

**Data note.** All results use the IBM HR Analytics Employee Attrition & Performance dataset: a *fictional* dataset created by IBM data scientists (1,470 employees, 35 fields, one undated snapshot), licensed ODbL 1.0 / DbCL 1.0. It is not real employee data, and no confidential employer data was used.
