# TalentIQ STATUS | Checkpoint 1 | 2 Dec 2026, ~17:15 Dubai time

## Summary
11 of 13 mandatory deliverables verified by executed code and inspection. **D10 Power BI is blocked** until the project can be opened in Power BI Desktop
on Shambhavi's laptop. D11 deck is complete except real Power BI screenshots for slide 15.

## Environment and access (verified, not assumed)
| Capability | Status | Evidence |
|---|---|---|
| Python 3.13, pandas, scikit-learn, LightGBM | Working | `requirements.txt`, executed notebooks |
| SQL engine | DuckDB 2.0.1 working | `warehouse/talentiq.duckdb`, run logs |
| Dataset download | Working via GitHub (IBM repo) | `data/bronze/_manifest.json` (SHA-256) |
| Power BI Desktop | Likely installed (Store app trace folder exists on laptop) | Not opened yet: **no laptop folder connected** |
| Microsoft Fabric | **Unverified / not used** | Must use a non-employer tenant; not attempted |
| LLM API for runtime insights | Not configured | Insights drafted by Claude in-session from aggregates and machine-verified |
| Laptop folder sync | **Blocked** | No folder connected to the chat |

## Completed (with tests)
- Bronze ingestion with hash and row gates; 6 logical extracts (one common source, disclosed).
- DuckDB Silver/Gold star schema; 28 DQ checks (27 PASS, 0 FAIL, 1 INFO) plus negative tests.
- 16 SQL analytics queries with saved outputs.
- 3 executed notebooks: data engineering, EDA (7 figures), ML (model comparison, held-out test, calibration, permutation importance, fairness).
- Out-of-fold risk scores and bands for all 1,470 employees loaded to Gold.
- Diagrams (DOT source + SVG/PNG), STTM (xlsx/md), DQ report, data model doc, ML evaluation report, model card, governance, lineage, licence.
- Grounded AI insights (13), validator, refusal Q&A; tests.
- Power BI PBIP generated: 8 tables, 12 relationships, 21 measures, 5 pages, 68 visuals; PBIR JSON valid against Microsoft schemas.
- 18-slide deck (validated, rendered, visually checked); speaker script and 24 viva Q&As.
- Executive summary: exactly 2 rendered A4 pages (docx + pdf).
- `python run_all.py` rebuilds everything from the raw file in about 35 s; 14/14 tests pass; facts identical across clean rebuilds.

## Unresolved / blockers
1. **D10 Power BI (mandatory):** open `07_PowerBI/TalentIQ/TalentIQ.pbip` in Desktop, refresh, reconcile KPIs (checklist in `07_PowerBI/POWERBI_GUIDE.md`), save .pbix, export page images. Needs a connected laptop folder.
2. Slide 15 screenshots depend on (1).
3. Microsoft Fabric bonus: needs a personal/university Fabric tenant (no employer account). Optional.
4. Student review and rehearsal (5 Dec). Contribution log below must be completed by the students.

## Human requests
- Connect an empty folder (e.g. `Documents\TalentIQ`) via **+ > Add folder** in the Claude desktop app, then reply. Claude will copy the repo there, open the PBIP in Power BI Desktop, fix any load errors and capture screenshots.
- Decide whether to attempt Fabric on a non-employer account.
- Choose a code licence before any public release (v1.1).

## Resume instructions
1. `pip install -r requirements.txt && python run_all.py` (expects "ALL STEPS OK").
2. `python 07_PowerBI/build_pbip.py "<absolute path to data\gold\ with trailing backslash>"`, then open the .pbip.
3. Rebuild deck: `node 11_Presentation/build/build_deck.js` (needs pptxgenjs); summary: `node 12_Final_Submission/build/build_exec_summary.js` (needs docx).

## Contribution log (actual, to be completed honestly)
| Date | Who | Work | Review |
|---|---|---|---|
| 2 Dec | Claude (AI, authorised) | Implemented pipeline, SQL, notebooks, model, PBIP generator, insights, docs, deck, summary | Pending: Shambhavi, Jessica |
| | Shambhavi | | |
| | Jessica | | |
