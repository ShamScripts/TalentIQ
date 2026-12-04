# TalentIQ final handover and core freeze

Prepared 3 Dec 2026. Submission deadline: 5 Dec 2026. Repository: https://github.com/ShamScripts/TalentIQ (public).
Package index: `00_START_HERE.md`. Dependencies and limitations: `DEPENDENCIES_AND_LIMITATIONS.md`. Agent prompts: `AGENT_PROMPT_Jessica.md`, `AGENT_PROMPT_Siddhi.md`. Shambhavi's checklist: `SHAMBHAVI_Final_Integration_and_Submission_Checklist.md`.

**Guard:** `python tools/check_frozen.py` lists frozen files changed on a branch (must be 0); `--restore` discards rebuild noise. `.github/CODEOWNERS` assigns frozen paths to Shambhavi for review.

## 1. What is frozen

The **core implementation is frozen**. No new scope is added until the team completes its assigned work.

| Frozen (core) | Paths |
|---|---|
| Ingestion, medallion pipeline, star schema, data-quality checks | `02_Data_Engineering/`, `04_SQL_Analytics/01_*` to `07_*` |
| External benchmarks (UCI Absenteeism, BLS JOLTS) | `src/talentiq/benchmarks.py`, `02_Data_Engineering/load_benchmarks.py`, `04_SQL_Analytics/08_*`, `09_*`, `01_Raw_Datasets/` |
| Attrition model, fairness investigation, risk scores, registry | `06_Machine_Learning/`, `src/talentiq/features.py`, `src/talentiq/registry.py` |
| Synthetic training demo | `src/talentiq/training_demo.py`, `data/demo/` |
| Governance, documentation generators, data sources | `09_Governance/`, `10_Documentation/`, `DATA_SOURCES.md` |

**Allowed changes to frozen paths:** bug fixes only, through a pull request that keeps CI green and changes no reported number without saying so in the PR description. The one planned change is Shambhavi regenerating the deck, executive summary and submission package after Jessica's J1.

**Open for team work:** Power BI (Jessica); Fabric (Shambhavi, reassigned 4 Dec); app, RAG, agentic AI, MLOps, CI/CD and deployment (Siddhi). Details and acceptance criteria are in the individual guides.

## 2. Verified state at freeze

| Item | Evidence |
|---|---|
| Baseline tag `v1.1.0` (commit `09d564b`) | Pushed; CI green on Ubuntu and Windows |
| `main` and all three team branches | CI green on Ubuntu and Windows (full rebuild from the raw file, all tests) |
| IBM data quality | 28 checks: 27 pass, 0 fail, 1 informational |
| Model | Held-out ROC-AUC 0.804, PR-AUC 0.592 (baseline 0.160); risk scores and metrics byte-compared before and after benchmark integration: unchanged |
| UCI benchmark | Licence verified (CC BY 4.0); 740 rows reconciled to the download; checks BU01-BU07: 0 failures, 1 informational |
| BLS JOLTS benchmark | Licence verified on the BLS copyright page (public domain; cite BLS); 7 series, 994 monthly values (Jan 2015 to Oct 2026), spot-checked to the raw file; checks BJ01-BJ06: 0 failures; BJ07: 7 preliminary values |
| Separation of benchmarks | No IBM keys in the `benchmark` schema (BU03, BJ06); model code never references benchmarks (test) |
| Public-repo safety | History sanitized; secret scan in CI; test blocks personal paths, personal emails and workspace links |

## 3. Who does what (owners are fixed)

| Owner | Mandatory for submission | Optional (portfolio) | Guide |
|---|---|---|---|
| Jessica Thomas | **J1** Power BI Desktop verification (only mandatory deliverable still open) | J7 Power BI external-context page (J2-J5 and J8 Fabric reassigned to Shambhavi on 4 Dec) | `Handover_Jessica_PowerBI_Fabric.md` |
| Siddhi Mishra | **S0** independent Windows build evidence | S1 RAG, S2 agentic AI (approval-gated), S3 app, S4 MLOps/CI, S5 restricted deployment, S6 architecture follow-ups, S7 benchmark panel | `Handover_Siddhi_App_AI_MLOps.md` |
| Shambhavi Jha | Merge J1, regenerate deck/summary/package, registration confirmation, final submission | Code licence decision with the team | `Handover_Shambhavi_Core_Integration.md` |

Claude does not implement J- or S-tasks.

## 4. Rules for everyone

1. Work on your own branch; open a pull request into `main`; Shambhavi reviews and merges. `main` should be protected (pull request + passing CI + code-owner review, no force pushes).
   Run `python tools/check_frozen.py` before every commit.
2. Re-clone if your clone predates 3 Dec 2026 (history was rewritten).
3. Never commit secrets, `.pbix` files, Power BI `.pbi` cache files, raw benchmark downloads, personal emails, workspace links or paths with your username. Run `git diff --staged` before each commit.
4. Never join benchmark tables to IBM employees or use them as model features. Show the comparability caveat wherever they appear.
5. No paid API calls and no public deployment without explicit team approval.
6. Record your own work and reviews in `00_Project_Management/Contribution_Register.xlsx`. Nobody fills in another member's rows.

## 5. Path to submission (5 Dec)

1. Jessica completes J1 and opens a PR with `07_PowerBI/verification.json` and the exported PDF.
2. Shambhavi merges, then runs `node 11_Presentation/build/build_deck.js`, `node 12_Final_Submission/build/build_exec_summary.js`, `python tools/build_submission.py` (no "NOT READY" line), then `python run_all.py` (ALL STEPS OK).
3. Siddhi commits S0 evidence.
4. All three complete their register rows; rehearsal with `11_Presentation/Speaker_Script_and_Viva.md`.
5. Tag the submitted commit (`v1.2.0`) from a laptop and submit.
