# Handover: Shambhavi Jha | Core analytics, HR intelligence, governance, integration and submission

Branch: `feature/shambhavi-core-integration`; merges into `main` happen here after review.

## Owned areas
| Area | Files | Acceptance | Evidence |
|---|---|---|---|
| HR domain review of findings and recommendations | `08_AI_Insights/AI_Insights_Report.md`, `10_Documentation/05_*.md` | Recommendations realistic, evidence-linked, no causal claims | Register rows W01, W21 |
| Governance and responsible AI | `09_Governance/*` | Prohibited uses, human oversight, fairness gap and synthetic-data labelling reviewed | Register W17 |
| Training-effectiveness demo labelling | `10_Documentation/06_*.md`, PBI page 6, app Experience page | "SYNTHETIC" visible everywhere; never used in model or findings | Screenshot notes |
| Integration of Jessica's and Siddhi's pull requests | `main` | `python run_all.py` ALL STEPS OK after each merge | PR links |
| Final submission | `tools/build_submission.py`, `12_Final_Submission/` | Manifest shows 13/13 Verified; deck 15-20 slides; summary exactly 2 pages | Package zip + manifest |
| Registration | programme coordinators | Three-member team confirmed | Email/confirmation |

## Final integration checklist (5 Dec)
1. Merge J1 (Power BI verified) first; regenerate deck, summary and package.
2. `python run_all.py` -> ALL STEPS OK; `python tools/build_submission.py` -> no "NOT READY" line.
3. All three members complete their register rows; rehearsal using `11_Presentation/Speaker_Script_and_Viva.md`.
4. Tag `v1.2.0` (or `v1.1.1` for fixes only) on the submitted commit.

## GitHub administration (Shambhavi)
1. Repo `ShamScripts/TalentIQ` stays **private**. Settings > Collaborators: invite Jessica and Siddhi (Write access).
2. Settings > Branches: protect `main` (require pull request + passing CI). Do not allow force pushes.
3. Merge order before submission: Jessica J1 -> regenerate deck/summary/package -> Siddhi S0 evidence -> final tag.
4. Dataset Tier 1 decision: see `10_Documentation/11_Dataset_Evaluation_and_Integration_Plan.md`.
