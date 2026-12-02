# Handover: Jessica Thomas | Power BI and Microsoft Fabric

Branch: `feature/jessica-powerbi-fabric` (from `main` at or after tag `v1.1.0`). Priority order: **J1 is mandatory and blocks submission**; J2-J5 are bonus.
Setup first: `10_Documentation/Windows_Setup_and_Run_Guide.md` steps 1-4.

## What already exists (verified) and what does not
| Item | State |
|---|---|
| PBIP project (10 tables, 15 relationships, 27 measures, 6 pages) | Generated; report JSON schema-valid. **Never opened in Power BI Desktop.** |
| Export verifier `tools/verify_powerbi_export.py` | Tested on generated PDFs |
| Fabric trial (BITS account <university account>) | **Active** (60 days from 2 Dec 2026), activated in the browser with Shambhavi's approval |
| Fabric workspace `TalentIQ` (id <workspace-id>) and Lakehouse `talentiq_lh` (id <lakehouse-id>) | **Created** (empty) |
| Fabric notebooks `fabric/notebooks/*.ipynb` (_common, nb01 Bronze, nb02 Silver, nb03 Gold) | Executed **locally with PySpark 4.0.5**: Gold matches DuckDB exactly (7/7 tables). **Not yet run in Fabric.** |
| Power BI Service | Power BI trial active on the BITS account (publishing to the TalentIQ workspace allowed) |

Workspace access: Shambhavi adds you as **Member** of the TalentIQ workspace (Manage access) with your own BITS account; do not share passwords.

## J1 (mandatory, 3 Dec): verify the Power BI report in Desktop
- **Files:** `07_PowerBI/TalentIQ/TalentIQ.pbip`, `07_PowerBI/build_pbip.py`, `07_PowerBI/POWERBI_GUIDE.md`, `07_PowerBI/TalentIQ_Measures.dax`
- **Steps:** regenerate with your path (`python 07_PowerBI\build_pbip.py "C:\...\TalentIQ\data\gold\"`), open the .pbip, Refresh, fix any load errors **in `build_pbip.py`** (not by hand only), save `07_PowerBI\TalentIQ.pbix`, export PDF to `07_PowerBI\exports\TalentIQ_report.pdf`, then
  `python tools\verify_powerbi_export.py 07_PowerBI\exports\TalentIQ_report.pdf --sales <card value> --overtime <card value>`.
- **Acceptance:** `07_PowerBI/verification.json` status `verified`; all 6 pages render; slicers filter both facts; page 6 is clearly labelled synthetic.
- **Evidence:** verification.json, the PDF, `.pbix`, page PNGs (auto-generated), any generator fixes committed; register rows W12/W13.
- **Then:** Shambhavi rebuilds deck/summary/package (`node 11_Presentation/build/build_deck.js`, `node 12_Final_Submission/build/build_exec_summary.js`, `python tools/build_submission.py`).

## J2 (bonus): run the medallion pipeline in Fabric
- **Files:** `fabric/notebooks/*.ipynb`, `fabric/run_local.py` (local reference), `fabric/local_parity_results.csv`
- **Steps:** in workspace TalentIQ: Import > Notebook > upload the 4 .ipynb files; attach `talentiq_lh` as default Lakehouse to each; run nb01 (downloads and hash-checks the raw CSV into Files/raw), nb02, nb03.
- **Acceptance:** Lakehouse Tables show bronze_*, silver_*, gold_* Delta tables; nb03 prints n=1470, leavers=237, rate=16.12; SQL analytics endpoint query `SELECT COUNT(*) FROM gold_fact_workforce_snapshot` returns 1470.
- **Evidence:** screenshots of the Lakehouse tables and notebook outputs; the SQL endpoint query result; a short note in `fabric/FABRIC_RUN_LOG.md`.

## J3 (bonus): extend Fabric to risk scores and the synthetic demo
- Write nb04 to load `data/gold/fact_retention_risk.csv` and `data/gold/demo_*.csv` (upload to Files/gold or fetch from the private repo) into Delta tables, keeping `is_synthetic`. **Acceptance:** row counts 1470 and 4115/8; demo tables stay prefixed `demo_`.

## J4 (bonus): Power BI on Fabric
- Build a Direct Lake (or import) semantic model on the gold_ tables, reuse the DAX in `TalentIQ_Measures.dax`, recreate or publish the report to the TalentIQ workspace.
- **Acceptance:** the same KPI values as SQL q01 (1,470 / 237 / 16.1%); screenshot of the published report. Do not share publicly.

## J5 (bonus): orchestration and lineage
- Data pipeline in Fabric running nb01 -> nb02 -> nb03; capture the workspace lineage view screenshot for the Data Lineage bonus.

## Dependencies
Power BI Desktop (latest), Python 3.13 env from `requirements.txt`; Fabric trial capacity (expires ~31 Jan 2027).

## Viva preparation
How DAX measures map to SQL definitions; why no date dimension; Direct Lake vs import; how parity was checked; what Fabric adds over the local DuckDB build.
