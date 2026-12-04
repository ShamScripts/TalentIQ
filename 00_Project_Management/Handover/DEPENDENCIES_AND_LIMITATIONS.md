# Integration dependencies and known limitations

Status as of 3 Dec 2026 (core frozen). Owners: **J** = Jessica Thomas, **S** = Siddhi Mishra, **SJ** = Shambhavi Jha.

## 1. Dependencies between team members

| # | Dependency | From | To | What is handed over | Blocks |
|---|---|---|---|---|---|
| 1 | Power BI verified (J1) | J | SJ | PR with `07_PowerBI/verification.json` (status `verified`), `07_PowerBI/exports/TalentIQ_report.pdf` and `page-*.png`; the `.pbix` sent **privately** (not in Git) | Deck and summary regeneration, submission package, D10/D11 sign-off |
| 2 | Deck and summary regenerated | SJ | All | Updated `11_Presentation/*.pptx`, `12_Final_Submission/*.pdf/.docx` (regenerated in Claude's workspace: the deck generator uses a theme helper that is not on team laptops) | Rehearsal |
| 3 | Windows build evidence (S0) | S | SJ | `00_Project_Management/evidence/siddhi/windows_build.txt` | Submission readiness gate G09 |
| 4 | Fabric workspace access | SJ | SJ | Not needed any more: Fabric reassigned to Shambhavi (4 Dec), who owns the workspace | none |
| 5 | Fabric run (J2) | SJ | SJ | Bronze/Silver/Gold Delta tables in `talentiq_lh` | J3, J4, J5, J8 |
| 6 | Power BI benchmark page (J7) | J | J | Needs J1 finished first | none |
| 7 | RAG v2 (S1) | S | S | Better retrieval + `search_docs` tool | S2 uses it |
| 8 | Live LLM (S2) | team | S | Written approval and budget before any paid API call; free local model allowed | S2 evaluation |
| 9 | Public app (S5) | team | S | Approval from all three before any public deployment; restricted deployment first | S5 |
| 10 | Collaborator access, `main` protection, CODEOWNERS review | SJ | J, S | Invitations; protection rule (PR + passing CI + code-owner review) | All PRs |
| 11 | Contribution register | each | SJ | Own rows only, with dates and evidence | Gate G11 |

**Shared files** (edit only with a reason in the PR; Shambhavi reviews): `requirements.txt`, `README.md`, `.gitignore`, `.github/`, `tests/test_infra.py`, `CONTRIBUTING.md`, `00_Project_Management/`. If Jessica and Siddhi both need `requirements.txt` changes, merge one PR first and rebase the other.

**No overlap by design:** Jessica works in `07_PowerBI/`, `fabric/`; Siddhi works in `app/`, `src/talentiq/{data,assistant,rag,llm,team}.py`, `rag/`, `mlops/`, `deploy/`, `Dockerfile`, `tests/test_app.py`. Frozen paths are listed in `tools/check_frozen.py`.

**Merge order before submission:** J1 → regenerate deck/summary/package (SJ) → S0 evidence → optional bonus PRs that keep CI green → final `v1.2.0` tag.

## 2. Known limitations (by design or data)

| Area | Limitation | Where documented |
|---|---|---|
| Data | IBM data is fictional, one undated snapshot: no annual turnover, no time trends, no exit dates or reasons | `10_Documentation/01_Problem_Statement.md`, `11_Dataset_Evaluation_and_Integration_Plan.md` |
| Data | Training outcomes are not observed; the training-effectiveness KPI is shown on a labelled **synthetic** demo only | `06_Training_Effectiveness_Demo.md` |
| Data | Three pay-rate fields are undocumented and excluded; no external pay benchmark | STTM, DQ report |
| Model | Associations, not causes; single snapshot; threshold chosen on out-of-fold data | `04_ML_Evaluation_Report.md` |
| Fairness | Recall for employees aged 50+ is 44% versus 84% for 18-29; disclosed and investigated, not removed | `06_Machine_Learning/04_fairness_investigation.ipynb`, Model Card |
| Benchmarks | Context only: UCI is one Brazilian company (2007-2010); JOLTS is the U.S. economy; neither is comparable with IBM's 16.1% snapshot rate. JOLTS annual figures are sums of monthly rates (approximation); October 2026 values are preliminary | `12_External_Benchmarks.md` |
| Assistant | Rule-based planner, not generative AI; first unseen hold-outs scored 8/15 and 9/13 before fixes | `08_AI_Assistant_Report.md` |
| RAG | TF-IDF retrieval recall@3 is 0.7 (fell from 0.9 as documents were added) | Siddhi S1 |
| Architecture | Surrogate keys by `ROW_NUMBER` (unstable under incremental loads); full reloads only; dependencies pinned but not locked; two LLM code paths | `10_Technical_Architecture_Review.md` |
| Reproducibility | A rebuild changes run-specific bytes (batch IDs, timings, pickled model); content and metrics are identical | `tools/check_frozen.py` |

## 3. Unresolved issues (need action)

| # | Issue | Owner | Needed for submission? |
|---|---|---|---|
| U1 | Power BI report never opened in Desktop; KPIs not reconciled (D10) | J | **Yes** |
| U2 | Deck has no real Power BI screenshots yet; executive summary predates the benchmarks and public repo (both regenerate after U1) | SJ | **Yes** |
| U3 | Independent Windows build by a team member (S0) | S | Yes (evidence of reproducibility) |
| U4 | Three-member registration not confirmed with the programme | SJ | **Yes** |
| U5 | Contribution register: all member validations pending | All | Yes |
| U6 | Siddhi's professional background not yet provided (shown as "to be confirmed" in deck and summary) | S, SJ | Recommended |
| U7 | Collaborators not invited; `main` not protected; CODEOWNERS review not enforced | SJ | Recommended |
| U8 | Fabric notebooks not run in Fabric (J2; reassigned, `fabric/FABRIC_RUNBOOK.md`) | SJ | No (bonus) |
| U9 | Code licence not chosen | All | No |
| U10 | Old pre-sanitization commits may stay reachable on GitHub by SHA until GitHub's cleanup (no secrets in them) | SJ | No; GitHub Support can purge |
| U11 | Tags cannot be pushed from Claude's workspace; push them from a laptop | SJ | Process note |
| U12 | Streamlit app not deployed; Docker image not built | S | No |
| U13 | Query labels q18-q20 are used twice (training demo and UCI benchmark). Output files have distinct full names, so nothing is overwritten; renumber the benchmark queries to q21-q28 after submission | SJ | No |
