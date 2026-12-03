# Contributing to TalentIQ (three-member team)

## Branches
| Branch | Owner | Purpose |
|---|---|---|
| `main` | Shambhavi Jha (integration) | Stable, submission-ready code only. Tag `v1.1.0` is the verified baseline. |
| `feature/jessica-powerbi-fabric` | Jessica Thomas | Power BI Desktop verification and Microsoft Fabric implementation |
| `feature/siddhi-app-ai-mlops` | Siddhi Mishra | Streamlit enhancements, RAG, agentic AI, MLOps, CI/CD, deployment |
| `feature/shambhavi-core-integration` | Shambhavi Jha | Core analytics, HR intelligence, governance, final integration and submission |

## Rules
1. Branch from `main`; open a pull request back to `main`; at least one other member reviews it.
2. Before every pull request: `python run_all.py` must end with `ALL STEPS OK` (it runs all tests). Then `python tools/check_frozen.py --restore` to discard rebuild noise, and `python tools/check_frozen.py` must show `FROZEN: 0`: the core is frozen (`00_Project_Management/Handover/FINAL_HANDOVER.md`).
3. Never commit `.env`, `.streamlit/secrets.toml`, credentials, tokens, employer data or real employee data.
4. Mandatory capstone deliverables take priority; bonus work must not break the baseline. If it does, revert and fix on the feature branch.
5. Record what you built and validated in `00_Project_Management/Contribution_Register.xlsx` (date + evidence). Do not record others' work as yours.
6. Commit messages: what changed and how it was verified (e.g. "Fabric nb03 run in workspace TalentIQ; parity 7/7 tables").
7. Generated outputs are rebuilt by `run_all.py`; edit generators (`build_*.py`, `.dot`, `build_deck.js`), not exported files.
