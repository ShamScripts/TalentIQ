# D01 Problem Statement | TalentIQ

**TalentIQ: AI-Powered Workforce Intelligence & Retention Analytics Platform**
Team: Shambhavi Jha (Human Resources and AI-enabled Human Capital Management); Jessica Thomas (Data Analytics); Siddhi Mishra (Applied AI and Intelligent Application Development (focus of project contributions)). Techoholic Capstone, Project 9: Workforce Analytics & Employee Attrition Prediction Platform.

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
| Analyze workforce trends | 20 SQL analytics queries and 4 executed notebooks, including EDA (department, role, tenure, promotion, pay, overtime, satisfaction, training) |
| Develop attrition risk model | Logistic regression selected over dummy, random forest and LightGBM; held-out test, calibration, explainability, fairness audit |
| Build CHRO dashboard | Native Power BI project (PBIP): 10 tables, 15 relationships, 27 DAX measures, 6 pages; report definition schema-valid. Desktop open/refresh verification recorded in the compliance tracker |
| ML: attrition prediction, retention risk scoring | Out-of-fold probabilities and Low/Medium/High bands for all 1,470 employees |
| KPIs | Attrition rate, employee satisfaction, retention risk: from observed data. Training effectiveness: **not measurable from observed data** (participation only); demonstrated on a clearly labelled synthetic module (completion, pass rate, learning gain) |

**Also delivered (v1.1):** a Streamlit web application (8 modules) on the same warehouse and model, and an AI workforce assistant that answers only through whitelisted read-only analytics tools.

**Out of scope:** real employee data, time-series turnover, causal or intervention-effect estimates, external pay benchmarking, production deployment.

## Why we chose this project
Employee attrition prediction is a commonly explored topic. We chose it deliberately because it brings together the professional interests and technical perspectives of our team: Shambhavi Jha works in Human Resources and AI-enabled Human Capital Management; Jessica Thomas works in Data Analytics; Siddhi Mishra brings Applied AI and Intelligent Application Development, the focus of her technical contributions to TalentIQ. We wanted to combine these perspectives, strengthen our professional portfolios, and learn how data engineering, machine learning and AI can address practical workforce challenges. Familiarity with the domain let us spend our effort on doing it rigorously: honest data limits,
leakage-safe modelling, fairness auditing and governance.

Our guiding philosophy: **predictive analytics should help organizations understand and support their employees, not simply predict
who might leave.** That is why TalentIQ reports aggregate segments, excludes protected attributes from the model, audits fairness and
forbids adverse individual decisions based on scores.

**Data note.** All results use the IBM HR Analytics Employee Attrition & Performance dataset: a *fictional* dataset created by IBM data scientists (1,470 employees, 35 fields, one undated snapshot), licensed ODbL 1.0 / DbCL 1.0. It is not real employee data, and no confidential employer data was used.
