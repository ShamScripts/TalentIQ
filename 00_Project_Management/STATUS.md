# TalentIQ STATUS | Checkpoint 11: bonus runs complete, final audit | 5 Dec 2026

| Item | Result |
|---|---|
| Windows laptop build | Fresh clone (commit 3ece336) on Windows 11, Python 3.13.17: ALL STEPS OK, 71 passed. Runs 1-2 failed one test (secrets scan read the in-repo `.venv`, then a quoted third-party line in the run-1 log); test scope fixed and the log line redacted. CI failed on 05b55e4 for the same reason and is green on Ubuntu and Windows from 3ece336 |
| Microsoft Fabric | nb01-nb03 ran in the Fabric workspace (free trial, no purchase): Bronze hash verified, Silver 5/5, Gold 1470 / 237 / 16.12 / 2.721 identical to local; lineage captured. SQL-endpoint query not verified; risk, demo, benchmark and Power BI tables not moved |
| Live LLM planner | Ollama `qwen2.5:3b` on the laptop: 52/75; correct tool 41/57; exact expected number 8/22; 8 answers withheld by the numeric guard; refusals 18/18 (input guard). Rule planner stays the default; not tuned to the questions |
| Public app | https://talentiq-capstone.streamlit.app, free tier, no secrets, 8/8 pages and 4 assistant checks verified live |
| Consistency | Single rounding from exact counts (HR 19.0%); three data categories; 28 query outputs vs 28 DQ checks vs 29 CSVs; original unseen vs post-fix regression results; extractive retrieval vs LLM RAG; JOLTS units and method; slides 14 and 20 wording |
| Still open (human) | Registration confirmation with the programme; members' validation entries in the contribution register; rehearsal; publishing the v1.2.0 release |

---

## Checkpoint 10: final consistency audit and clean-clone test | 5 Dec 2026

| Item | Result |
|---|---|
| Clean-clone reproducibility (Linux) | Fresh clone of `main`, fresh virtual environment: ALL STEPS OK in 51 s; 71 passed; all 29 SQL CSV outputs (28 query outputs plus the data-quality results), model metrics, risk scores, insights and retrieval results identical to the committed files (only run timings differ). App starts from the repository alone: 8/8 pages, no errors |
| Consistency audit | Test count now read live from pytest (summary said 66); screenshots recaptured from v1.2.0 (sidebar showed v1.1); "cannot disagree" claims replaced with "figures reconcile" plus the 11/11 Power BI check; headline numbers in README, deck, summary, viva bank and demo guide traced to pipeline outputs (no mismatches found) |
| Power BI | `TalentIQ.pbip` canonical; `TalentIQ_verified.pbip` is content-identical (same visuals, pages, theme, model) and is kept in the repository but left out of the package. Only data path is the `DataFolder` parameter (default `C:\TalentIQ\data\gold\`); guide explains how to change it |
| Brief compliance | 13/13 checklist items mapped and verified; Brief 9 tasks, KPIs, clues and bonus items in `12_Final_Submission/Brief_Compliance_and_Bonus_Matrix.md` |
| Deployment | Review passed (`deploy/DEPLOYMENT_REVIEW.md`); not deployed, awaiting team approval |
| Still open | Windows laptop build and live Ollama evaluation (script ready: `tools/laptop_final_checks.ps1`); Fabric cloud run (bonus, needs sign-in); Siddhi's own perspective wording; registration confirmation; members' validation entries in the contribution register; rehearsal; v1.2.0 tag |

---

## Checkpoint 9: Siddhi's enhancements integrated (PR #2) | 4 Dec 2026

- **Merged:** Siddhi's commit e5c5b25 (hybrid BM25 + TF-IDF retrieval, search_docs tool, drift-monitor configuration, benchmark panel), preserved with her authorship. Integration fixes recorded separately as Shambhavi Jha's work (register W24, W25).
- **Verified:** retrieval recall@3 19/20 on the development set (reproduced) and 17/20 (0.85) on 20 unseen questions; assistant bank 42/42 and hold-outs unchanged; full pipeline ALL STEPS OK, 71 tests; CI green on Ubuntu and Windows with pip-audit (no known vulnerabilities).
- **Not verified:** live LLM (Ollama download blocked in the build environment; paid API not approved); Windows laptop build (CI evidence only, G09 partial); Streamlit deployment (not done, needs approval); Fabric cloud run (bonus).

## Checkpoint 8: Power BI merged, 13/13 mandatory deliverables verified | 4 Dec 2026

| Item | Result |
|---|---|
| Jessica's Power BI (PR #1, commit `070f9fb`, author Jessica23) | Reviewed and merged with a merge commit (authorship preserved). Changes confined to `07_PowerBI/`; frozen core untouched; CI green on Ubuntu and Windows; GitGuardian clean |
| Independent verification | `tools/verify_powerbi_export.py` re-run on her PDF reproduces `verification.json` exactly (11/11 value checks). 12 further dashboard figures checked against the warehouse (overtime share, travel, median income by level, years since promotion, no-training share, age-band attrition, Sales Rep risk): all match. Slicer checks (Sales 20.6%, Overtime 30.5%) are Jessica's Desktop readings and equal SQL |
| Visual review | 6 consistent pages; governance and synthetic labels present. Cosmetic only: raw field names in slicer headers; right-most columns cut off in three tables (pages 4-6) |
| Integration fixes | Removed a corrupted third project copy (`TalentIQ.pbix.*`, 7 files of zero bytes) from `main`; it remains in commit `070f9fb`. Power BI guide notes the Desktop-saved project is now the source of truth and `build_pbip.py` must not be re-run |
| Deck and summary | Regenerated: real Power BI pages on slide 16, "Power BI verified" on slides 4 and 19; summary still exactly 2 pages |
| Trackers | Mandatory 13/13 verified; readiness gates G01-G08 verified; contribution register W13 records Jessica's work with evidence, validation columns left for members |
| Build | ALL STEPS OK; 66 passed; submission package builds with no NOT READY line |
| Still open | Siddhi S0 and enhancements (nothing pushed); Fabric (bonus, needs sign-in); registration confirmation; members' own register rows; rehearsal; v1.2.0 tag |

---

## Checkpoint 7: final presentation and summary prepared | 4 Dec 2026

| Item | Result |
|---|---|
| Presentation | Rebuilt as one platform story in four acts (20 slides): new platform-overview and three-datasets slides, simplified native architecture, data-flow and star-schema diagrams (detailed versions stay in `03_Data_Modelling/diagrams/`), external-context slide, merged model slide, stronger conclusion. Speaker notes rewritten (no outdated Fabric statements). Validated; all 20 slides visually checked; PPTX and PDF |
| Executive summary | Exactly 2 pages with about 2 lines of slack: three data sources and their purposes, benchmark findings, verified / not-yet-verified status |
| Single status source | `00_Project_Management/integration_status.json` drives the deck and summary; Power BI status comes only from `07_PowerBI/verification.json` |
| Consistency | 16 key figures cross-checked across deck, summary, README, demonstration guide and viva bank: no contradictions; no claim that Power BI or Fabric is verified |
| Guides | `11_Presentation/Project_Demonstration_Guide.md` (allocation, storyline, 5-minute demo with fallbacks; demo questions tested), viva bank, README final |
| Build | ALL STEPS OK; 66 passed; submission package builds: 11/13 verified, D10 and D11 wait for Jessica's Power BI work |
| Team branches | No new commits from Jessica or Siddhi as of this checkpoint |

---

## Checkpoint 6: benchmarks complete, core frozen | 3 Dec 2026, evening Dubai time

## Done (verified)
| Item | Result |
|---|---|
| BLS JOLTS | Licence read on the official BLS copyright page (public domain except previously copyrighted photos and illustrations; cite BLS; emblem not used). 7 series, 994 monthly values (Jan 2015 to Oct 2026) with official titles from `jt.industry` / `jt.dataelement`; spot-checked to the raw file; BJ01-BJ06 0 failures, BJ07 7 preliminary values (info) |
| UCI Absenteeism | Integrated earlier today; BU checks 0 failures |
| Independence | Benchmarks in a separate schema with no IBM keys (BU03, BJ06); model code never references them (test). Risk scores and model metrics identical to `v1.1.0` (byte comparison; only run timings differ) |
| Full rebuild | ALL STEPS OK; IBM DQ 27 pass / 0 fail / 1 info; 66 passed, 0 skipped (4 Dec) |
| Documentation | README, `DATA_SOURCES.md` (hashes, citations, changes), `12_External_Benchmarks.md` (findings and caveats), architecture and data-flow diagrams, compliance tracker (new Submission_Readiness sheet) |
| Handover | Team handover package (internal; removed from the public tree on 5 Dec 2026 and kept in Git history): three guides, `FINAL_HANDOVER.md`, `DEPENDENCIES_AND_LIMITATIONS.md`, agent prompts for Jessica and Siddhi, Shambhavi's integration and submission checklist. Frozen-core guard `tools/check_frozen.py` and `.github/CODEOWNERS`. Deck roadmap slide corrected (20 slides, validated) |
| Tag | `v1.1.0` verified on GitHub at `09d564b`; tag CI green |

## Core freeze
The core is frozen from this commit. No new datasets or scope until Jessica and Siddhi complete their assigned work. Recommended: tag this commit `v1.2.0-core` from a laptop.

## Open (owners)
1. Jessica: J1 Power BI Desktop verification (mandatory); optional J2-J5, J7, J8.
2. Siddhi: S0 Windows build evidence; optional S1-S7.
3. Shambhavi: merge J1, regenerate deck, summary and package; registration confirmation; collaborator invitations and `main` protection; final `v1.2.0` tag.
4. All: contribution register rows; rehearsal; code licence decision.

---

## Checkpoint 5: public release preparation | 3 Dec 2026, afternoon Dubai time

## Done (verified)
| Item | Result |
|---|---|
| Repository | `github.com/ShamScripts/TalentIQ` is **public** by team decision (instructor review, portfolio) |
| Sanitization | Personal email, Fabric workspace and Lakehouse IDs, local user paths and employer references removed from the tree **and from every commit** (history rewritten, force-pushed). Every historical blob scanned, including text inside Office and PDF files: no remaining hits. The programme brief PDF is no longer distributed (kept locally, git-ignored). Old warehouse binaries dropped from history |
| Secrets | None found in the tree or history; CI secret scan plus a new test blocking local paths, personal emails and workspace links |
| CI | **Green on ubuntu-latest and windows-latest** for `main` and all three team branches (latest: run 47099101388, commit f8866fe: full rebuild, DQ 27 pass / 0 fail / 1 info, 63 passed, 2 skipped, ALL STEPS OK; baseline run 47096386171 at 09d564b). Failures found and fixed on the way: missing `python-pptx` pin; pandas 3 keyword-only `sheet_name`; a Windows temp path with the username in notebook output (now scrubbed) |
| README, attribution | Public README; `DATA_SOURCES.md` with licences, integrity hash (IBM file byte-identical to IBM's GitHub copy) and changes made |
| External benchmarks | **UCI Absenteeism integrated** (3 Dec): licence CC BY 4.0 verified on the official page; download, CSV and minimised-file hashes in the manifest; 740 rows, 36 workers, 5,124 hours reconciled row by row; BU checks 0 failures (1 info); CI green on Ubuntu and Windows. **BLS JOLTS:** files received (all 7 series present, to Oct 2026); waiting for `jt.industry` and `jt.dataelement` (official series titles) and the BLS licence check. Core freeze takes effect when JOLTS is in (see `CONTRIBUTING.md`) |
| Handover guides | Public-repo rules, re-clone instruction, new tasks J7, J8 (Jessica) and S7 (Siddhi), RAG baseline 0.7 |
| Local rebuild | ALL STEPS OK; 63 passed, 2 skipped (benchmark data tests, until the files are present) |

## Open
1. **v1.1.0 tag**: pushed from the laptop; verified on GitHub at `09d564b`; tag CI run green.
2. **Benchmark data**: download UCI and JOLTS files manually, run `load_benchmarks.py`, commit the extracts; verify the BLS licence page.
3. **D10 Power BI Desktop verification (mandatory)**: Jessica J1.
4. **Code licence**: to be chosen by the three authors.
5. Collaborator invitations, `main` branch protection, registration confirmation, contribution register reviews, Siddhi S0.
6. GitHub may keep the pre-rewrite commits reachable by their old SHA until garbage collection; for guaranteed removal, contact GitHub Support (no secrets were in them).

---

## Checkpoint 4: pre-handover infrastructure | 2 Dec 2026, ~23:59 Dubai time

## Added after checkpoint 4 (3 Dec, ~00:15)
- Architecture review (`10_Documentation/10_Technical_Architecture_Review.md`); dataset evaluation and plan (`10_Documentation/11_Dataset_Evaluation_and_Integration_Plan.md`).
- Warehouse file untracked from Git; app bootstraps it (7.5 s). Rebuild: ALL STEPS OK, 59 passed. RAG recall@3 now 0.8 on the larger corpus.

## Verified this checkpoint
| Item | Result |
|---|---|
| Full rebuild | ALL STEPS OK (15 steps, ~56 s); 59 passed |
| Baseline | Tag `v1.1.0` on the verified commit |
| Fabric | University (BITS) account confirmed; no employer account used; free Fabric + Power BI trial activated with explicit approval; workspace `TalentIQ` and Lakehouse `talentiq_lh` created |
| Fabric notebooks | Bronze/Silver/Gold PySpark notebooks executed locally: Gold identical to DuckDB (7/7 tables); not yet run in Fabric |
| RAG starter | Retrieval with citations; recall@3 = 0.9, then 0.8 after two new documents joined the corpus |
| LLM framework | Disabled by default; budget, dry-run, identifier guard, grounding check; mock-tested; no live calls, no charges |
| MLOps | Integrity + PSI drift monitor; injected drift detected in tests |
| Deployment | Dockerfile, deploy guide, .env and secrets templates (not built/deployed) |
| Handover | Guides for Jessica, Siddhi, Shambhavi; CONTRIBUTING with branch model; Integration_Status_Report.md |

## Blockers requiring people
1. **D10 Power BI Desktop verification (mandatory)**: Jessica, task J1.
2. **GitHub push**: repo created; pushes from the cloud development workspace are refused until its GitHub App is installed on `ShamScripts/TalentIQ`.
   Fallback (from the laptop, PowerShell, in `Downloads\TalentIQ`): `git remote add origin https://github.com/ShamScripts/TalentIQ.git`;
   `git push -u origin main`; `git push origin feature/jessica-powerbi-fabric feature/siddhi-app-ai-mlops feature/shambhavi-core-integration`; `git push origin v1.1.0`.
3. **Streamlit Community Cloud**: signed in (account active); private deployment by Siddhi after CI is green and with approval.
4. **Windows build**: Siddhi S0.
5. **Registration** of the three-member team; **reviews** in the contribution register.

## Previous checkpoints

## Team update (2 Dec, 21:45)
TalentIQ is now a **three-member team: Shambhavi Jha, Jessica Thomas and Siddhi Mishra**. Single source of truth: `00_Project_Management/team.json`.
- **Siddhi Mishra:** professional background and contributions are **pending**; nothing has been invented or attributed. Artifacts show "to be confirmed".
- **Registration:** the official brief (11 pages) contains **no team-size, team-composition or registration rules**, so it neither permits nor forbids three members.
  **Action:** confirm the change from two to three members with the Tecoholic programme coordinators (and update any registration form) before submission.
- Updated: deck (title, motivation slide, provisional presenter on every slide's notes, 6 slides each), speaker script and viva, executive summary
  (still 2 pages), problem statement and governance docs, README, portfolio case studies, LinkedIn drafts, carousel, CV entries, storyboard, publication checklist, trackers.
- New: `Contribution_Register.xlsx` (who implemented and who validated each of 23 workstreams; all member validations "Pending" until recorded), presentation allocation sheet.
- Technical implementation unchanged; tests now 49/49 (two new team tests).


## Summary
Mandatory: **11 of 13 deliverables verified**. D10 Power BI is **blocked on a human step** (computer use is disabled for the organisation, so
the AI-assisted development tooling cannot operate Power BI Desktop). D11 (deck) is partially verified until real Power BI screenshots exist.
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
| Laptop sync | Team member laptop (Windows) | Latest commit present |

## Integration findings (verified, not assumed)
- **Computer use:** disabled by organisation policy (screenshot from user). Power BI Desktop cannot be driven by the AI-assisted development tooling.
- **Power BI Modeling MCP / Desktop bridge / TOM:** require a Windows process on the laptop; the laptop shell is a Linux VM and the
  cloud workspace cannot download .NET/NuGet (proxy 403). Not available in this session.
- **Fabric:** requires the user's personal or university sign-in in the browser; not yet provided.
- **LLM API:** no key; no charges incurred; LLM planner tested with mocks only.

## Blockers and human actions
1. **Power BI (mandatory):** open `07_PowerBI\TalentIQ\TalentIQ.pbip`, Refresh, Save as `TalentIQ.pbix`, Export to PDF `07_PowerBI\exports\TalentIQ_report.pdf`,
   report Sales attrition card (expect 20.6%) and Overtime = Yes (expect 30.5%). The integration step then converts the PDF to page images, reconciles every KPI, writes
   `07_PowerBI/verification.json`, and regenerates the deck and summary with real screenshots.
2. **Fabric (bonus):** name a personal/university account and sign in at app.fabric.microsoft.com in the desktop app's built-in browser.
3. **Publication:** choose a code licence; approve any GitHub push (needed to run CI on Windows).
4. **Contribution register:** all three members record actual work and reviews; Siddhi's background to be provided.
5. **Registration:** confirm the three-member team with the programme coordinators.

## Resume instructions
`pip install -r requirements.txt && python run_all.py`; app: `streamlit run app/TalentIQ.py`; trackers: `python 00_Project_Management/build_trackers.py`;
deck: `node 11_Presentation/build/build_deck.js` (env PPTX_SKILL for theme helper); summary: `node 12_Final_Submission/build/build_exec_summary.js`.

## Contribution register
Maintained in `00_Project_Management/Contribution_Register.xlsx` (23 workstreams). Implementation to date: Shambhavi Jha, plus Jessica Thomas (W13) and Siddhi Mishra (W24).
Validation by Shambhavi Jha, Jessica Thomas and Siddhi Mishra: **Pending** for every workstream until each member records date and evidence.
