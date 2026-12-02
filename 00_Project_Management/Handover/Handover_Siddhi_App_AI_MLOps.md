# Handover: Siddhi Mishra | Streamlit, RAG, Agentic AI, MLOps, CI/CD, Deployment

Branch: `feature/siddhi-app-ai-mlops`. Professional background: pending confirmation. Everything here is **bonus/portfolio**: it must not break `python run_all.py`.
Setup first: `10_Documentation/Windows_Setup_and_Run_Guide.md` steps 1-4 (this doubles as the independent Windows build check, S0).

## What already exists (verified) and what does not
| Component | State | Files |
|---|---|---|
| Streamlit app, 8 modules | Working; headless tests on every page | `app/TalentIQ.py`, `app/talentiq_ui.py`, `src/talentiq/data.py`, `tests/test_app.py` |
| Assistant (rule-based planner + guarded tools) | Working; dev bank 42/42, hold-outs 8/15 and 9/13 before fixes | `src/talentiq/assistant.py`, `08_AI_Insights/eval_assistant.py` |
| RAG starter (TF-IDF retrieval + citations) | Working; recall@3 = 0.9 on 10 questions | `src/talentiq/rag.py`, `rag/retrieval_eval.json` |
| LLM framework (anthropic / openai_compat / mock; budget, dry-run, identifier guard, grounding check) | Mock-tested only; **no live call made** | `src/talentiq/llm.py`, `tests/test_infra.py` |
| MLOps monitor (integrity + PSI drift) | Working; detects injected drift in tests | `mlops/monitor.py`, `.github/workflows/model-monitor.yml` |
| CI (Linux + Windows), Dockerfile, deploy guide, secrets templates | Written; **CI not yet executed** (repo not pushed); Docker not built | `.github/workflows/ci.yml`, `Dockerfile`, `deploy/STREAMLIT_CLOUD.md`, `.env.example`, `.streamlit/secrets.toml.example` |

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
- After the repo is pushed: confirm `ci.yml` is green on ubuntu-latest **and windows-latest**; add branch protection on `main` (require CI).
- Extend `mlops/monitor.py` (scheduled report artifact, thresholds in config, alert summary); optionally log runs with MLflow.
- **Acceptance:** CI run links; monitor report artifact from the workflow. **Evidence:** links/screenshots in `00_Project_Management/evidence/siddhi/`.

## S5 Deployment
Follow `deploy/STREAMLIT_CLOUD.md`. Private/restricted first; public only with all three members' approval. **Acceptance:** all 8 pages load on the deployed URL. **Evidence:** URL + screenshots.

## Dependencies
Python 3.13 + requirements; optional: `sentence-transformers`, `rank-bm25`, Ollama, `anthropic` (approval), Docker Desktop.

## Viva preparation
Why retrieval-first RAG; how hallucinated numbers are blocked; rule planner vs LLM planner trade-offs; PSI meaning; CI on Windows.
