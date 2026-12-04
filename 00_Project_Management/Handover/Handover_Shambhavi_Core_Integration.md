# Handover: Shambhavi Jha | Core analytics, HR intelligence, governance, integration and submission

> **Fabric reassigned (4 Dec 2026):** Jessica could not access her university account, so Shambhavi owns J2-J5 and J8 using her BITS account and the existing workspace (`fabric/FABRIC_RUNBOOK.md`). Jessica keeps J1 and J7. Bonus only: after the mandatory deliverables are submission-ready.

> **Status at handover (3 Dec 2026):** the core implementation is frozen (see `FINAL_HANDOVER.md`). Do not change frozen paths (pipeline, SQL 01-09, model, benchmarks, governance, documentation generators) except for a bug fix through a reviewed pull request. Your branch starts from the frozen `main`; CI is green on Ubuntu and Windows.

Branch: `feature/shambhavi-core-integration`; merges into `main` happen here after review.

## Owned areas
| Area | Files | Acceptance | Evidence |
|---|---|---|---|
| HR domain review of findings and recommendations | `08_AI_Insights/AI_Insights_Report.md`, `10_Documentation/05_*.md` | Recommendations realistic, evidence-linked, no causal claims | Register rows W01, W21 |
| Governance and responsible AI | `09_Governance/*` | Prohibited uses, human oversight, fairness gap and synthetic-data labelling reviewed | Register W17 |
| Training-effectiveness demo labelling | `10_Documentation/06_*.md`, PBI page 6, app Experience page | "SYNTHETIC" visible everywhere; never used in model or findings | Screenshot notes |
| Integration of Jessica's and Siddhi's pull requests | `main` | `python run_all.py` ALL STEPS OK after each merge | PR links |
| Final submission | `tools/build_submission.py`, `12_Final_Submission/` | Manifest shows 13/13 Verified; deck 15-20 slides; summary exactly 2 pages | Package zip + manifest |
| External benchmarks | `src/talentiq/benchmarks.py`, `02_Data_Engineering/load_benchmarks.py`, `04_SQL_Analytics/08_*.sql`, `09_*.sql`, `DATA_SOURCES.md` | Separate schema; BU and BJ checks pass; never in the model | `q22`, `q25` outputs |
| Registration | programme coordinators | Three-member team confirmed | Email/confirmation |

## Final integration checklist (5 Dec)
1. Merge J1 (Power BI verified) first; regenerate deck, summary and package.
2. `python run_all.py` -> ALL STEPS OK; `python tools/build_submission.py` -> no "NOT READY" line.
3. All three members complete their register rows; rehearsal using `11_Presentation/Speaker_Script_and_Viva.md`.
4. Tag `v1.2.0` (or `v1.1.1` for fixes only) on the submitted commit.

## GitHub administration (Shambhavi)
1. Repo `ShamScripts/TalentIQ` is **public** (instructor review, portfolio). History was sanitized on 3 Dec 2026 (personal email, Fabric IDs, local paths, employer references and the programme brief removed from every commit). Settings > Collaborators: invite Jessica and Siddhi (Write access); tell them to re-clone.
2. Settings > Branches: protect `main` (require pull request + passing CI). Do not allow force pushes.
3. Merge order before submission: Jessica J1 -> regenerate deck/summary/package -> Siddhi S0 evidence -> final tag.
4. Tags: the workspace proxy cannot push tags, so tags are pushed from your laptop (`git push https://github.com/ShamScripts/TalentIQ.git <tag>`). `v1.1.0` = sanitized baseline, CI green.
5. Tier 1 datasets: **done 3 Dec.** UCI Absenteeism and BLS JOLTS integrated, licences verified at source, 14 checks, IBM model unchanged. No further datasets until the team's work is complete. To refresh JOLTS later: put the four BLS files in `01_Raw_Datasets/external_downloads/` and rerun `load_benchmarks.py`; commit only the extract and manifest.
6. Code licence: decide with Jessica and Siddhi (`13_Portfolio/Licensing_Options.md`) and add a `LICENSE` file; until then the code is not licensed for reuse.
7. Before every push to the public repo: `git diff --staged` for emails, workspace links, local paths and secrets.
