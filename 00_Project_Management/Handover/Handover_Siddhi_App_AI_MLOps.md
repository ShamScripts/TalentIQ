# Handover: Siddhi Mishra | Streamlit, RAG, Agentic AI, MLOps, CI/CD, Deployment

> **Status at handover (3 Dec 2026):** the core implementation is frozen (see `FINAL_HANDOVER.md`). Do not change frozen paths (pipeline, SQL 01-09, model, benchmarks, governance, documentation generators) except for a bug fix through a reviewed pull request. Your branch starts from the frozen `main`; CI is green on Ubuntu and Windows.

Branch: `feature/siddhi-app-ai-mlops`. Professional background: pending confirmation. Everything here is **bonus/portfolio**: it must not break `python run_all.py`.
Setup first: `10_Documentation/Windows_Setup_and_Run_Guide.md` steps 1-4 (this doubles as the independent Windows build check, S0).

## What already exists (verified) and what does not
| Component | State | Files |
|---|---|---|
| Streamlit app, 8 modules | Working; headless tests on every page | `app/TalentIQ.py`, `app/talentiq_ui.py`, `src/talentiq/data.py`, `tests/test_app.py` |
| Assistant (rule-based planner + guarded tools) | Working; dev bank 42/42, hold-outs 8/15 and 9/13 before fixes | `src/talentiq/assistant.py`, `08_AI_Insights/eval_assistant.py` |
| RAG starter (TF-IDF retrieval + citations) | Working; recall@3 = 0.9 on the original corpus, 0.8 after the review documents were added, **0.7 after the benchmark documents were added on 3 Dec (current baseline)**. Misses: the data-quality question now retrieves the benchmark doc; the IBM licence question retrieves the dataset-evaluation doc | `src/talentiq/rag.py`, `rag/retrieval_eval.json` |
| LLM framework (anthropic / openai_compat / mock; budget, dry-run, identifier guard, grounding check) | Mock-tested only; **no live call made** | `src/talentiq/llm.py`, `tests/test_infra.py` |
| MLOps monitor (integrity + PSI drift) | Working; detects injected drift in tests | `mlops/monitor.py`, `.github/workflows/model-monitor.yml` |
| CI (Linux + Windows), Dockerfile, deploy guide, secrets templates | **CI green on Ubuntu and Windows** for `main`, the three team branches and tag `v1.1.0`; Docker image not built | `.github/workflows/ci.yml`, `Dockerfile`, `deploy/STREAMLIT_CLOUD.md`, `.env.example`, `.streamlit/secrets.toml.example` |

## S0 (needed for submission): independent Windows build
Follow the Windows guide in a fresh folder. **Acceptance:** `ALL STEPS OK`, all tests pass. **Evidence:** console output saved to `00_Project_Management/evidence/siddhi/windows_build.txt`.

## S1 RAG: from retrieval to grounded answers
- Improve retrieval (try `sentence-transformers` embeddings or BM25 + re-ranking); keep TF-IDF as fallback.
- Add a `search_docs` tool to `assistant.py` for methodology/governance questions; answer with `llm.grounded_answer` when an LLM is enabled, else return the extractive answer.
- **Acceptance:** recall@3 >= 0.9 on an **expanded** eval set (add at least 10 new questions written before tuning, and report both); faithfulness: every number and citation in answers traceable (validator passes); refusal for out-of-corpus questions. **Evidence:** `rag/retrieval_eval.json` before/after, test results.

## S2 Agentic AI (live LLM, approval-gated)
- Use `src/talentiq/llm.py`. Free option first: a local Ollama model via `openai_compat`. A paid API (`anthropic`) needs written team approval and a budget (`TALENTIQ_LLM_MAX_CALLS`).
- Run the assistant question bank with the LLM planner (`TALENTIQ_USE_LLM=1`) and compare against the rule planner.
- **Acceptance:** zero fabricated numbers accepted (validator), refusals still enforced, results table: accuracy / refusal / rejection rates per planner. **Evidence:** eval CSV + short report in `08_AI_Insights/`. Never label the rule planner as generative AI.

## S3 Streamlit enhancements
Ideas: page-level explanations, export of an aggregate PDF/CSV report, scenario explorer at **segment** level, accessibility (keyboard, contrast). **Acceptance:** `tests/test_app.py` extended for new features and passing; new screenshots via `tools/screenshot_app.py`.

## S4 MLOps and CI/CD
- CI is already green on ubuntu-latest and windows-latest. Add a dependency audit step (`pip-audit`) to `ci.yml`; branch protection on `main` is set by Shambhavi (repo owner).
- Extend `mlops/monitor.py` (scheduled report artifact, thresholds in config, alert summary); no MLflow: the architecture review found it unnecessary at this scale.
- **Acceptance:** CI run links; monitor report artifact from the workflow. **Evidence:** links/screenshots in `00_Project_Management/evidence/siddhi/`.

## S5 Deployment
Follow `deploy/STREAMLIT_CLOUD.md`. Private/restricted first; a public deployment only with all three members' approval and Shambhavi's go-ahead (the repo being public does not approve a public app). **Acceptance:** all 8 pages load on the deployed URL. **Evidence:** URL + screenshots.


## GitHub workflow (public repo `ShamScripts/TalentIQ`)
1. Accept the collaborator invitation from Shambhavi (GitHub > Settings > Collaborators). The repo is **public** (instructor review and portfolio): everything you push, including commit messages, is visible to anyone.
   History was rewritten on 3 Dec 2026 to remove personal data. If you cloned before that, delete the old clone and clone again; never push from an old clone.
2. Clone and switch to your branch (PowerShell):
```powershell
git clone https://github.com/ShamScripts/TalentIQ.git
cd TalentIQ
git switch feature/siddhi-app-ai-mlops
py -3.13 -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
python run_all.py          # must end with ALL STEPS OK before you change anything
```
3. Work in small commits on `feature/siddhi-app-ai-mlops`; push with `git push`. CI runs on every push (Linux + Windows); keep it green.
   **Before every commit:** `python tools/check_frozen.py`. It must report `FROZEN: 0`. A plain `python run_all.py` rewrites about 20 frozen files with run-specific noise (batch IDs, timings, model bytes); discard it with `python tools/check_frozen.py --restore`. If you believe a frozen file has a real bug, open an issue or a separate bug-fix PR for Shambhavi instead of changing it on your branch.
4. Open a pull request into `main` when a task meets its acceptance criteria; Shambhavi reviews and merges. Do not push to `main` directly.
5. Never commit `.env`, `.streamlit/secrets.toml`, keys, passwords, `.pbix` files over 50 MB, or any employer or real employee data. Also keep out personal emails, Fabric or Power BI workspace IDs and links, and local paths containing your username (for example in the PBIP `DataFolder`: set it in Desktop, do not commit it). Run `git diff --staged` before every commit.

## Exact deliverables checklist
| ID | Deliverable | Path | Done when |
|---|---|---|---|
| S0 | Windows build evidence (**needed for submission**) | `00_Project_Management/evidence/siddhi/windows_build.txt` | ALL STEPS OK on Windows; tests pass |
| S1 | RAG v2 (better retrieval + `search_docs` tool) | `src/talentiq/rag.py`, `src/talentiq/assistant.py`, `rag/retrieval_eval.json` | recall@3 >= 0.9 (current baseline 0.7) on an expanded, pre-registered question set; tests added |
| S2 | LLM planner routed through `talentiq.llm` + evaluation | `src/talentiq/assistant.py`, `08_AI_Insights/llm_eval_*.csv` | No fabricated numbers accepted; refusals hold; approval recorded for any paid API |
| S3 | Streamlit enhancements | `app/talentiq_ui.py`, `tests/test_app.py`, new screenshots | Tests pass; screenshots captured |
| S4 | `pip-audit` in CI; monitor report artifact | `.github/workflows/ci.yml`, `mlops/monitor.py` | CI green on Linux + Windows with the new steps; run links recorded |
| S5 | Private deployment (Streamlit Cloud or Docker) | `deploy/` notes + URL in evidence | All 8 pages load; access restricted |
| S7 | (Optional) benchmark panel in the app | `app/talentiq_ui.py` reading `benchmark.*` via `src/talentiq/data.py`; test in `tests/test_app.py` | Panel shows source, licence and the comparability caveat; hidden gracefully when `benchmark_status.json` says data is awaiting download |
| S6 | Architecture follow-ups | see `10_Documentation/10_Technical_Architecture_Review.md` sections 5-7 | Each item closed or justified |

## Dependencies
Python 3.13 + requirements; optional: `sentence-transformers`, `rank-bm25`, Ollama, `anthropic` (approval), Docker Desktop.

## Viva preparation
Why retrieval-first RAG; how hallucinated numbers are blocked; rule planner vs LLM planner trade-offs; PSI meaning; CI on Windows.
