# TalentIQ team handover package (3 Dec 2026)

The core implementation is **approved and frozen** (`FINAL_HANDOVER.md`). Remaining work is the team's assigned Power BI work (Jessica), Fabric (Shambhavi, reassigned 4 Dec) and app, RAG, agentic AI and MLOps work (Siddhi), plus final integration and submission (Shambhavi). Deadline: **5 Dec 2026**.

| # | Need | Document |
|---|---|---|
| 1 | Individual implementation guides | `Handover_Jessica_PowerBI_Fabric.md`, `Handover_Siddhi_App_AI_MLOps.md`, `Handover_Shambhavi_Core_Integration.md` |
| 2 | GitHub repository and branch instructions | "GitHub workflow" section in each guide; `FINAL_HANDOVER.md` section 4; `CONTRIBUTING.md` |
| 3 | Current status and submission readiness | `../STATUS.md`; `../TalentIQ_Compliance_Tracker.xlsx` (sheets `Mandatory_Compliance`, `Portfolio_Enhancements`, `Submission_Readiness`) |
| 4 | Exact deliverables and acceptance criteria | "Exact deliverables checklist" in each guide; `../TalentIQ_Compliance_Tracker.xlsx`; `10_Documentation/Validation_Guides/` |
| 5 | Setup and execution | `10_Documentation/Windows_Setup_and_Run_Guide.md`; README "Run it"; step 1 of each agent prompt |
| 6 | Current presentation and executive summary | `11_Presentation/TalentIQ_Final_Presentation.pptx` (20 slides), `11_Presentation/Speaker_Script_and_Viva.md`, `12_Final_Submission/TalentIQ_Executive_Summary.pdf/.docx` (2 pages). Both are regenerated after Jessica's J1 |
| 7 | Integration dependencies | `DEPENDENCIES_AND_LIMITATIONS.md` section 1 |
| 8 | Known limitations and unresolved issues | `DEPENDENCIES_AND_LIMITATIONS.md` sections 2 and 3 |
| 9 | Prompts for AI coding agents | `AGENT_PROMPT_Jessica.md`, `AGENT_PROMPT_Siddhi.md` |
| 10 | Shambhavi's final checklist | `SHAMBHAVI_Final_Integration_and_Submission_Checklist.md` |

## Repository at a glance
- Repo: https://github.com/ShamScripts/TalentIQ (public). Branches: `main` (frozen core; Shambhavi enables protection, checklist section A), `feature/jessica-powerbi-fabric`, `feature/siddhi-app-ai-mlops`, `feature/shambhavi-core-integration`. All four start from the same frozen commit; CI is green on Ubuntu and Windows for each.
- Tags: `v1.1.0` (baseline, `09d564b`). Recommended: `v1.2.0-core` on the freeze commit; `v1.2.0` on the submitted commit.
- Guard: `python tools/check_frozen.py` before every commit (must show `FROZEN: 0`); `--restore` discards the rebuild noise that `python run_all.py` creates in frozen files. `.github/CODEOWNERS` lets `main` protection require Shambhavi's review for frozen paths.

## Who starts with what
| Member | First task | Then |
|---|---|---|
| Jessica | Clone to `C:\TalentIQ`; **J1** Power BI Desktop verification (mandatory) | Send the `.pbix` to Shambhavi privately; J7 (bonus). Fabric (J2-J5, J8) reassigned to Shambhavi |
| Siddhi | **S0** Windows build evidence | S4, S1, S3, S7, S6; S2 and S5 only after approval |
| Shambhavi | Section A of the checklist (invitations, branch protection, Fabric access, registration) | Review PRs; regenerate deck and summary after J1; submit; Fabric bonus (`fabric/FABRIC_RUNBOOK.md`) |
