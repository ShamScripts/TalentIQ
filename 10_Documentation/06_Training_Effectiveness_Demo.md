# Training Effectiveness KPI: observed limitation and synthetic demonstration

## 1. Observed data: what can and cannot be measured
The IBM dataset contains one training field, `TrainingTimesLastYear` (sessions attended, 0-6). It has no assessments, completion records,
programme identifiers or outcomes, so **training effectiveness cannot be measured from observed data**. TalentIQ reports observed
*participation* (2.8 sessions on average) and its weak association with attrition (Spearman rho = -0.05).

## 2. Why not a supplementary real dataset?
Any external training-outcome dataset would describe different people. Joining it to IBM employees by an arbitrary ID would fabricate
records, the specific failure our governance rules forbid. Web search was not available in this build environment, and we found no
licensed public dataset that both describes these fictional employees and records training outcomes.

## 3. Synthetic demonstration module (clearly labelled)
`src/talentiq/training_demo.py` generates a reproducible demonstration (seed 2068 = project seed 42 + 2026) so the platform can show the KPI capability end to end:
- **Real input used:** only `employee_number`, `department` and the real `TrainingTimesLastYear`. Each employee has exactly that many enrolments (check TD02).
- **Generated:** programme (8 programmes, department eligibility), completion status, pre-score, post-score (completers only), learning gain, pass flag (pass mark 70).
- **Never used:** attrition, pay, satisfaction, performance. Synthetic outcomes cannot echo or explain attrition, and they are **not** model features.
- **Separation:** DuckDB schema `demo`, Power BI tables prefixed `demo_` and measures prefixed `SYN`, a labelled Power BI page, and labelled app sections. Every row has `is_synthetic = TRUE`, `record_source = 'SYNTHETIC_DEMO'`.

### Checks (executed, `04_SQL_Analytics/07_training_demo.sql`)
| check_id   | check_name                                                                         |   failed_records |
|:-----------|:-----------------------------------------------------------------------------------|-----------------:|
| TD01       | Every enrolment links to a real IBM employee and programme                         |                0 |
| TD02       | Enrolments per employee = IBM TrainingTimesLastYear                                |                0 |
| TD03       | Scores within 0-100                                                                |                0 |
| TD04       | Post score present if and only if completed                                        |                0 |
| TD05       | All rows flagged synthetic                                                         |                0 |
| TD06       | Enrolment IDs unique                                                               |                0 |
| TD07       | Programme eligibility respected (dept-specific programmes only in that department) |                0 |

### Demonstration KPIs (synthetic)
| KPI | Definition | Synthetic value |
|---|---|---|
| Completion rate | completed / enrolled | 85.54% |
| Pass rate | post score >= 70, among completers | 41.96% |
| Average learning gain | post minus pre score (points), completers | 8.56 |
| Programme effectiveness | Effective: gain >= 10 and pass >= 50%; Moderate: gain >= 6; else Review | see table |

| programme_id   | programme_name                | scope                  |   enrolments |   completion_rate_pct |   pass_rate_pct |   avg_learning_gain |   standardised_gain | effectiveness_rating   |
|:---------------|:------------------------------|:-----------------------|-------------:|----------------------:|----------------:|--------------------:|--------------------:|:-----------------------|
| TP06           | Laboratory Quality and Safety | Research & Development |          449 |                  87.1 |            55.8 |               13.97 |                1.17 | Effective              |
| TP08           | People Analytics Basics       | Human Resources        |           32 |                  87.5 |            53.6 |               11.83 |                1.15 | Effective              |
| TP01           | Onboarding Essentials         | All                    |          745 |                  84.7 |            52.1 |               11.6  |                0.98 | Effective              |
| TP05           | Consultative Selling          | Sales                  |          232 |                  85.8 |            46.7 |               10.11 |                0.94 | Moderate               |
| TP02           | Data Literacy Foundations     | All                    |          718 |                  85.2 |            40.5 |                8.61 |                0.74 | Moderate               |
| TP04           | Leading Teams                 | All                    |          747 |                  85   |            36.7 |                6.48 |                0.56 | Moderate               |
| TP07           | Research Methods              | Research & Development |          451 |                  86.5 |            33.3 |                6.04 |                0.49 | Moderate               |
| TP03           | Wellbeing and Resilience      | All                    |          741 |                  85.6 |            33.3 |                5.16 |                0.43 | Review                 |

**Interpretation rule:** these numbers show that the KPI pipeline, SQL, dashboard and app work. They are **not** evidence about any real
organisation's training. With real LMS data (enrolments, assessments, completion), the same tables and measures apply unchanged.
