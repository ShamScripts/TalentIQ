# Official compliance and acceptance gates

Source: Capstone Project Briefs 2026.pdf, pages 9 and 11. Acceptance
tests are our proposed implementation checks, not extra official
requirements.

## Project 9

Business problem: Organizations face workforce attrition and talent
retention challenges. Objective: Build an HR analytics solution that
predicts employee attrition and improves workforce planning. Sources:
HRMS, Payroll, Performance Reviews, Training Records, Exit Data.
Mandatory tasks: create employee analytics warehouse; analyze workforce
trends; develop attrition risk model; build CHRO dashboard. ML:
Attrition Prediction and Retention Risk Scoring. KPIs: Attrition Rate,
Employee Satisfaction, Training Effectiveness, Retention Risk. Student
clues: tenure and promotions, salary competitiveness, learning
participation, department-level attrition. Success question: Which
employees are likely to leave and what actions can prevent it?

## Mandatory checklist

1.  **Problem Statement**: Business problem, objectives, scope, team
    motivation.
2.  **Architecture Diagram**: Actual implemented architecture; editable
    and export.
3.  **Data Flow Diagram**: Sources, layers, transformations and outputs.
4.  **Data Quality Report**: Executed checks, counts, issues and fixes.
5.  **Source-to-Target Mapping**: Field-level types, rules and
    provenance.
6.  **Star/Snowflake Schema**: Grain, keys, relationships and diagram.
7.  **SQL Scripts**: Executed DDL, loading, validation and analytics.
8.  **Python Notebooks**: Executed engineering, EDA and ML notebooks.
9.  **ML Evaluation Report**: Held-out metrics, risk scoring,
    limitations.
10. **Power BI Dashboard**: Native functional report; reconciled KPIs.
11. **Final Presentation (15--20 Slides)**: Editable deck, actual
    results, 18 slides proposed.
12. **Executive Summary (2 Pages)**: Exactly two rendered pages; actual
    findings.
13. **Business Recommendations & Future Roadmap**: Evidence-linked
    actions, limitations and next releases.

## Official rubric

-   Business Understanding & Problem Definition: 10%
-   Data Acquisition & Engineering: 15%
-   Data Quality & Data Preparation: 10%
-   Data Modeling & SQL Analytics: 10%
-   Exploratory Data Analysis: 10%
-   Machine Learning Implementation: 15%
-   Dashboard & Visualization: 10%
-   AI-Powered Insights: 5%
-   Documentation & Governance: 5%
-   Final Presentation & Business Recommendations: 10%

## Official bonus areas

Microsoft Fabric, Databricks, Real-time Streaming, RAG, Agentic AI,
MLOps, CI/CD, Data Lineage, Governance Framework, AI-powered Decision
Support. No specific bonus weights are stated. Prioritize Fabric,
governance, lineage and grounded AI; others optional.

## Final acceptance gate

Every requirement must have an artifact path, test/evidence and review
status. Re-run pipeline, SQL and notebooks; reconcile dashboard metrics;
verify model split and leakage checks; test report filters; verify AI
claims against metrics; open all files and inspect formatting; count
presentation slides and executive summary pages; verify links, licenses
and absence of secrets. Record any unresolved KPI gap, missing native
report or unverified platform as a blocker. No simulated result may be
described as real. Both students review and rehearse. Final submission
and public release require approval.
