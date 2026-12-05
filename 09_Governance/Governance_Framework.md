# TalentIQ Governance Framework

Applies to v1.0 and v1.1. Team: Shambhavi Jha, Jessica Thomas and Siddhi Mishra. Review responsibilities are assigned in `00_Project_Management/Contribution_Register.xlsx`; all three members review before release.

## 1. Data
| Principle | TalentIQ practice |
|---|---|
| Lawful, licensed source | Public IBM fictional dataset, ODbL 1.0 / DbCL 1.0, attribution in README. No confidential employer or personal employee data is used anywhere. |
| Provenance | Source URL and SHA-256 recorded; the load stops if the hash changes (`data/bronze/_manifest.json`). |
| Minimisation | No names or contact data exist. Constant and undocumented fields are dropped before Gold. Public demos show aggregate segments only. |
| Lineage | Bronze -> Silver -> Gold -> outputs, documented in the data-flow diagram, STTM and SQL scripts (`lineage.md`). |
| Quality | 28 automated checks plus negative tests; the pipeline exits non-zero on any failure. |
| Access | Local repository; raw data and warehouse are re-creatable from the hashed source. Publication needs all three team members' approval. |

## 2. Model
- Model card: `Model_Card.md`. Protected attributes (gender, age, marital status) excluded from inputs, retained only for fairness audit.
- Fairness reviewed at every retrain: recall, false positive rate and selection rate by gender, age band and marital status. Known gap: lower recall for 50+.
- Scores are out-of-fold and labelled "retrospective classification". Calibration and band back-testing published.

## 3. Human oversight and appropriate reliance
- The model **informs** a human conversation; it never decides. Every action triggered by a band requires an HR professional's review.
- Users see uncertainty (confidence intervals, band back-test) and the limitations list next to scores, to discourage over-reliance.
- Disagreement is expected: a manager's knowledge of an employee overrides a score; the reverse is not allowed.

## 4. Prohibited uses
Automated termination; promotion denial; pay decisions; discipline; performance rating; surveillance; sharing individual scores outside HR governance;
any use of the model on real employees without a fresh legal, privacy and fairness assessment, consultation and new validation on that population.

## 5. AI-generated insights
Narratives are drafted by an AI model from aggregate facts only; every number is bound to a verified metric and machine-checked; causal language is
blocked in descriptive and predictive statements; unsupported, causal and individual questions are refused. No employee-level data is sent to any external AI service.

## 6. AI-use disclosure
AI-assisted development tools were used to support project implementation, debugging, documentation and technical exploration, in accordance with the programme's permitted use of AI agents. Project ownership, direction and accountability remain with the respective team members.
Every reported result was produced by executed code with saved evidence. Individual contributions, including which work was AI-assisted, are recorded
in `00_Project_Management/Contribution_Register.xlsx`, not inferred.

## 7. Release controls
Public release (GitHub, LinkedIn) requires all three team members' approval, a secrets scan (automated test), licence attribution and accurate labelling:
prototype status, fictional data, actual results, AI assistance, no employer endorsement, no production deployment.
