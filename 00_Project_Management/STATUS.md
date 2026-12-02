# TalentIQ STATUS | Checkpoint 3: integration and submission readiness | 2 Dec 2026, ~23:30 Dubai time

## Operational verification this checkpoint
| Item | Result | Evidence |
|---|---|---|
| Full rebuild (Linux) | ALL STEPS OK, 13 steps, ~55 s | `python run_all.py` |
| Tests | 50 passed | `python -m pytest -q tests` |
| Windows readiness (static) | 73 file reads/writes made explicit UTF-8; UTF-8 mode in run_all and CI; Poppler replaced by PyMuPDF; platform-aware Python/Chrome calls | `10_Documentation/07_Technical_Audit.md`, commit log |
| Windows build (actual) | **Not yet run on Windows**: the laptop shell is a Linux VM and computer use is disabled; CI (windows-latest) needs GitHub connected | Human/CI step below |
| Power BI verifier | Tested on generated PDFs (accepts correct, rejects wrong) | `tests/test_v11_components.py` |
| Power BI Desktop | **Not opened yet** (D10 blocked) | needs a team member |
| Fabric | **Blocked**: the Claude app's built-in browser is signed in with the employer account (shambhavi@employer.com) and Fabric started a signup with it; Claude closed the tab before any action. Needs a BITS/personal account | |
| GitHub CI | **Blocked**: no GitHub account linked to Claude (gh token invalid; list_repos refused) | |
| Submission package | Built: 13 folders, PDFs of reports, manifest; reports 2 deliverables not fully verified (D10, D11) | `python tools/build_submission.py` |

## Corrections made at source (generators and diagrams)
Slides 5, 6, 7, 9, 16 (pages and notes), 19; architecture, data-flow and star-schema diagrams; executive summary footer (v1.1.0) and page-2 balance
(still exactly 2 pages); problem statement (20 SQL queries), data model (demo tables), Power BI guide (10 tables, 6 pages, 18 relationships listed); tracker slide count.

## Team
Three members: Shambhavi Jha, Jessica Thomas, Siddhi Mishra (background pending). Allocation: `00_Project_Management/Team_Task_Allocation.md`.
Validation guides: `10_Documentation/Validation_Guides/`. Windows guide: `10_Documentation/Windows_Setup_and_Run_Guide.md`.
No human review is marked complete; all register validations remain Pending until recorded by the member.

## Genuine blockers requiring people
1. **Power BI (mandatory):** Jessica (or any member) opens the PBIP on Windows, refreshes, saves `.pbix`, exports the PDF, runs `tools/verify_powerbi_export.py`.
2. **Windows build:** Siddhi (or any member) follows the Windows guide on a clean folder and records the result; or connect GitHub so CI runs on windows-latest.
3. **GitHub (optional for submission):** connect GitHub in Claude settings and create an empty **private** repo; approve the push.
4. **Fabric (optional bonus):** sign in with a BITS/personal account in a browser profile without the employer session.
5. **Registration:** confirm the three-member team with the programme.

## Previous checkpoints

## Team update (2 Dec, 21:45)
TalentIQ is now a **three-member team: Shambhavi Jha, Jessica Thomas and Siddhi Mishra**. Single source of truth: `00_Project_Management/team.json`.
- **Siddhi Mishra:** professional background and contributions are **pending**; nothing has been invented or attributed. Artifacts show "to be confirmed".
- **Registration:** the official brief (11 pages) contains **no team-size, team-composition or registration rules**, so it neither permits nor forbids three members.
  **Action:** confirm the change from two to three members with the Techoholic programme coordinators (and update any registration form) before submission.
- Updated: deck (title, motivation slide, provisional presenter on every slide's notes, 6 slides each), speaker script and viva, executive summary
  (still 2 pages), problem statement and governance docs, README, portfolio case studies, LinkedIn drafts, carousel, CV entries, storyboard, publication checklist, trackers.
- New: `Contribution_Register.xlsx` (who implemented and who validated each of 23 workstreams; all member validations "Pending" until recorded), presentation allocation sheet.
- Technical implementation unchanged; tests now 49/49 (two new team tests).


## Summary
Mandatory: **11 of 13 deliverables verified**. D10 Power BI is **blocked on a human step** (computer use is disabled for the organisation, so
Claude cannot operate Power BI Desktop). D11 (deck) is partially verified until real Power BI screenshots exist.
Trackers: `TalentIQ_Compliance_Tracker.xlsx` (Mandatory_Compliance and Portfolio_Enhancements sheets) and the original execution tracker.

## Verified this checkpoint (executed, with evidence)
| Item | Evidence | Result |
|---|---|---|
| Full rebuild | `python run_all.py` (11 steps) | ALL STEPS OK in ~50 s; facts identical across rebuilds |
| Tests | `python -m pytest -q tests` | 47 passed in 9.91s |
| Synthetic training-effectiveness module | `04_SQL_Analytics/07_training_demo.sql`, `10_Documentation/06_Training_Effectiveness_Demo.md` | 7/7 checks; 4,115 synthetic enrolments; schema `demo` |
| Fairness investigation (age 50+) | `06_Machine_Learning/04_fairness_investigation.ipynb` | Cause identified; gap disclosed; no age feature |
| Model packaging fix | `src/talentiq/features.py`; registry | Model loads outside notebook; metrics unchanged |
| AI assistant | `src/talentiq/assistant.py`; `08_AI_Insights/08_AI_Assistant_Report.md` | Dev bank 42/42; hold-outs 8/15 and 9/13 before fixes |
| Streamlit app (8 modules) | `app/`; `tests/test_app.py`; screenshots | All pages render; filter + chat interactions pass |
| Technical audit | `10_Documentation/07_Technical_Audit.md` | 19 findings; 5 fixed; blockers listed |
| Deck (20 slides) / executive summary (2 pages) | `11_Presentation`, `12_Final_Submission` | OOXML valid; page count 2; overclaims removed |
| Power BI model extended | PBIP: 10 tables, 15 relationships, 27 measures, 6 pages, 79 visuals | PBIR schema: 0 errors (engine not yet run) |
| Laptop sync | `C:\TalentIQ` | Latest commit present |

## Integration findings (verified, not assumed)
- **Computer use:** disabled by organisation policy (screenshot from user). Power BI Desktop cannot be driven by Claude.
- **Power BI Modeling MCP / Desktop bridge / TOM:** require a Windows process on the laptop; the laptop shell is a Linux VM and the
  cloud workspace cannot download .NET/NuGet (proxy 403). Not available in this session.
- **Fabric:** requires the user's personal or university sign-in in the browser; not yet provided.
- **LLM API:** no key; no charges incurred; LLM planner tested with mocks only.

## Blockers and human actions
1. **Power BI (mandatory):** open `07_PowerBI\TalentIQ\TalentIQ.pbip`, Refresh, Save as `TalentIQ.pbix`, Export to PDF `07_PowerBI\exports\TalentIQ_report.pdf`,
   report Sales attrition card (expect 20.6%) and Overtime = Yes (expect 30.5%). Claude then converts the PDF to page images, reconciles every KPI, writes
   `07_PowerBI/verification.json`, and regenerates the deck and summary with real screenshots.
2. **Fabric (bonus):** name a personal/university account and sign in at app.fabric.microsoft.com in the Claude app's built-in browser.
3. **Publication:** choose a code licence; approve any GitHub push (needed to run CI on Windows).
4. **Contribution register:** all three members record actual work and reviews; Siddhi's background to be provided.
5. **Registration:** confirm the three-member team with the programme coordinators.

## Resume instructions
`pip install -r requirements.txt && python run_all.py`; app: `streamlit run app/TalentIQ.py`; trackers: `python 00_Project_Management/build_trackers.py`;
deck: `node 11_Presentation/build/build_deck.js` (env PPTX_SKILL for theme helper); summary: `node 12_Final_Submission/build/build_exec_summary.js`.

## Contribution register
Maintained in `00_Project_Management/Contribution_Register.xlsx` (23 workstreams). Implementation to date: Claude (AI, authorised by the programme).
Validation by Shambhavi Jha, Jessica Thomas and Siddhi Mishra: **Pending** for every workstream until each member records date and evidence.
