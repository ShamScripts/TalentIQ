# Technical Audit (v1.1, 2 December 2026)

Scope: provenance, dependencies, reproducibility, data quality, STTM, SQL, modelling, leakage, validation, calibration, fairness,
explainability, risk scoring, AI assistant, application, security. Status reflects executed checks, not intentions.

## Findings and actions
| # | Area | Finding | Severity | Action / status |
|---|---|---|---|---|
| A1 | Model packaging | `InternalPayRatio` was defined inside notebook 03, so the saved model could not be loaded by other programs | High | **Fixed**: moved to `src/talentiq/features.py`; retrained; test metrics and bands identical; load test added |
| A2 | Assistant validation | Number validator read CSV with comma separators, merging values; 3 valid answers were wrongly withheld | Medium | **Fixed** (pipe-separated); unit test for fabricated numbers |
| A3 | Assistant routing | Question bank found 10/42 failures on first run; hold-out sets scored 8/15 and 9/13 **before** fixes | Medium | General synonym/guardrail fixes; both hold-out results recorded as measured; see `08_AI_Insights/assistant_eval_summary.json` |
| A4 | Assistant safety | Hold-out found individual-level and causal questions answered with aggregates instead of refused (no individual data exposed) | High | **Fixed**: broader guardrail patterns; tests added |
| A5 | Risk bands | Base-rate cut-off produced a Medium band of 69 people | Low | **Fixed in v1.0**: validated F2/F1 thresholds |
| A6 | Fairness | Recall for age 50+ = 44% vs 84% for 18-29 | High (disclosed) | **Investigated** (notebook 04): older leavers resemble stayers (longer tenure, higher level and pay). Not corrected with age; governance controls adopted |
| A7 | Temporal leakage | Tenure fields for leavers are recorded at exit; survey timing unknown | Medium (inherent) | Disclosed everywhere; model labelled retrospective; prospective use needs dated snapshots |
| A8 | Train/test separation | Split before preprocessing; all transforms in pipelines; threshold on OOF development data; test used once | OK | Tests assert threshold source and disjoint rows |
| A9 | Out-of-fold scoring | Dashboard scores are 5-fold OOF on all rows | OK | Note: OOF scores come from 5 different fold models; registered model is the development-set fit |
| A10 | Calibration | Close overall; slight over-prediction mid-range, under-prediction in top octile | Low | Reported in ML report |
| A11 | Protected attributes | Excluded from inputs; correlated proxies remain (tenure, total working years, job level) | Medium | Fairness audit each retrain |
| A12 | SQL / RI | 28 DQ + 7 synthetic-module checks pass; FK constraints declared; negative tests detect injected defects | OK | |
| A13 | Reproducibility | `python run_all.py` rebuilds all outputs from the hashed raw file in ~50 s; facts identical across rebuilds | OK (Linux) | Windows: CI workflow includes `windows-latest`, **not yet executed** (repository not pushed) |
| A14 | Power BI | PBIP schema-valid; TMDL and DAX not yet executed by a Power BI engine | **Blocker** | Computer use is disabled by the organisation; human open/refresh/export required |
| A15 | Machine-specific paths | Generated PBIP contains the laptop data path (Power Query needs an absolute path) | Low | Regenerate with `build_pbip.py <path>`; documented |
| A16 | Secrets | Automated scan (tests + CI step); no keys in repo; LLM key only via environment variable | OK | |
| A17 | Dependencies | Pinned in `requirements.txt`; optional `anthropic` and `playwright` not required for build/tests | OK | |
| A18 | LLM planner | Implemented with mocked tests; **not run live** (no API key; no charges incurred) | Disclosed | Live evaluation is a v1.2 item requiring approval |
| A19 | Fabric | Not accessible in this session (needs personal/university sign-in) | Blocker for bonus | Local DuckDB implementation retained |

## Model versioning
Registered `talentiq-attrition-1.0.0`: artifact SHA-256 `99dd947b8fabe57f...`, training data SHA-256 `aace8378e7997081...`,
raw source `a5c31e38bd7fafc9...` (`06_Machine_Learning/artifacts/model_registry.json`).

## Test evidence
`python -m pytest -q tests` covers: hash/manifest, DQ results, grain, risk fact, KPI reconciliation (SQL vs Python vs Gold CSV),
split/threshold rules, STTM coverage, insight grounding and validator negatives, Q&A refusals, secrets scan, synthetic-module
rules, assistant guardrails, SQL-injection resistance of filters, small-group suppression, LLM tool loop (mocked), model loading,
and headless rendering of all 8 app pages with filter and chat interactions. Latest result is recorded in `00_Project_Management/STATUS.md`.
