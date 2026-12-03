# TalentIQ: account and integration status report (updated 3 Dec 2026, ~00:15 Dubai)

Rule: "Verified" means executed and checked in this session; anything else is stated as it is.

## Accounts and platforms
| Platform | Account | Status | Evidence | Next step / owner |
|---|---|---|---|---|
| Microsoft Fabric | Shambhavi's university (BITS Pilani) account. No employer account used. | **Trial active** (Fabric + Power BI, 60 days, West Europe capacity), activated with Shambhavi's explicit approval | Profile panel showed the BITS account and "Free account" before activation; "Your Fabric and Power BI trials are active" dialog | Add Jessica as workspace Member (Shambhavi) |
| Fabric workspace | same | **Created**: `TalentIQ` on Fabric Trial capacity | Workspace link shared privately with the team | Jessica J2 |
| Fabric Lakehouse | same | **Created**: `talentiq_lh` (schemas enabled; SQL analytics endpoint provisioning) | Lakehouse link shared privately with the team | Jessica imports and runs notebooks |
| Fabric notebooks | n/a | **Executed locally** in PySpark 4.0.5: Gold identical to DuckDB (7/7 tables, 0 numeric difference). **Not executed in Fabric** | `fabric/local_parity_results.csv`, `tests/test_infra.py` | Jessica J2 |
| Power BI Service | BITS | **Power BI trial active** (59 days shown); publishing to the TalentIQ workspace permitted by licence | Fabric header "Power BI trial: 59 days left" | Jessica J1/J4 (publish only after Desktop verification) |
| Power BI Desktop | team member's laptop | **Not opened** (computer use disabled by organisation) | none | **Jessica J1 (mandatory)** |
| GitHub | ShamScripts | Private repo `ShamScripts/TalentIQ` **created by Shambhavi**; attached for read. **Push refused** (gate `repo_not_connected`: Claude GitHub App not installed on the repo) | check_repo_access result | Install the Claude GitHub App on this repo, or push from the laptop with the bundle (commands in STATUS) |
| GitHub Actions CI | n/a | Workflows written (Linux + Windows CI; model monitor) | `.github/workflows/` | Runs automatically after push (Siddhi S4) |
| Streamlit Community Cloud | shamscripts (signed in by Shambhavi) | **Account active**: workspace lists 3 existing apps, so deployment is available. Private-repo deployment of TalentIQ **not yet tested**; nothing deployed | share.streamlit.io "shamscripts' apps" | After CI is green: private deployment by Siddhi (S5) with approval |
| LLM API | none | No key; **no calls made; no charges** | `src/talentiq/llm.py` disabled by default | Approval needed for paid API; Ollama option free |

## Repository state
- Tag **v1.1.0** = verified baseline (run_all ALL STEPS OK, 50 tests at that commit).
- After v1.1.0: Fabric starter, RAG starter, LLM framework, MLOps monitor, Docker/deploy/secrets templates, CONTRIBUTING, handover guides. Full rebuild re-verified; test count recorded in STATUS.md.
- Branches (local, pushed once the repo exists): `main`, `feature/jessica-powerbi-fabric`, `feature/siddhi-app-ai-mlops`, `feature/shambhavi-core-integration`.

## Mandatory deliverable blockers
Only **D10 Power BI** (and D11 screenshots that depend on it). Owner: Jessica (J1). Nothing else blocks submission except the registration confirmation and the team reviews.
