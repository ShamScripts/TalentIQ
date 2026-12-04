# Handover: Jessica Thomas | Power BI and Microsoft Fabric

> **Fabric reassigned (4 Dec 2026):** Jessica could not access her university account, so Shambhavi owns J2-J5 and J8 using her BITS account and the existing workspace (`fabric/FABRIC_RUNBOOK.md`). Jessica keeps J1 and J7.

> **Status at handover (3 Dec 2026):** the core implementation is frozen (see `FINAL_HANDOVER.md`). Do not change frozen paths (pipeline, SQL 01-09, model, benchmarks, governance, documentation generators) except for a bug fix through a reviewed pull request. Your branch starts from the frozen `main`; CI is green on Ubuntu and Windows.

Branch: `feature/jessica-powerbi-fabric` (from `main` at or after tag `v1.1.0`). Priority order: **J1 is mandatory and blocks submission**; J2-J5 are bonus.
Setup first: `10_Documentation/Windows_Setup_and_Run_Guide.md` steps 1-4.

## What already exists (verified) and what does not
| Item | State |
|---|---|
| PBIP project (10 tables, 15 relationships, 27 measures, 6 pages) | Generated; report JSON schema-valid. **Never opened in Power BI Desktop.** |
| Export verifier `tools/verify_powerbi_export.py` | Tested on generated PDFs |
| Fabric trial (Shambhavi's BITS university account) | **Active** (60 days from 2 Dec 2026), activated in the browser with Shambhavi's approval |
| Fabric workspace `TalentIQ` and Lakehouse `talentiq_lh` (links shared privately by Shambhavi) | **Created** (empty) |
| Fabric notebooks `fabric/notebooks/*.ipynb` (_common, nb01 Bronze, nb02 Silver, nb03 Gold) | Executed **locally with PySpark 4.0.5**: Gold matches DuckDB exactly (7/7 tables). **Not yet run in Fabric.** |
| Power BI Service | Power BI trial active on the BITS account (publishing to the TalentIQ workspace allowed) |

Workspace access: Shambhavi adds you as **Member** of the TalentIQ workspace (Manage access) with your own BITS account; do not share passwords.

## J1 (mandatory, 3 Dec): verify the Power BI report in Desktop
- **Files:** `07_PowerBI/TalentIQ/TalentIQ.pbip`, `07_PowerBI/build_pbip.py`, `07_PowerBI/POWERBI_GUIDE.md`, `07_PowerBI/TalentIQ_Measures.dax`
- **Path rule (public repo):** the committed `DataFolder` is `C:\TalentIQ\data\gold\`. Easiest: clone the repo to `C:\TalentIQ` so it works unchanged. Otherwise set your path only inside Desktop (Transform data > Edit parameters > DataFolder) and **do not commit** `expressions.tmdl` with it (`git checkout -- 07_PowerBI/TalentIQ/TalentIQ.SemanticModel/definition/expressions.tmdl` before committing); the privacy test fails CI if a `C:\Users\<name>` path is committed.
- **Steps:** open the .pbip, Refresh, fix any load errors **in `build_pbip.py`** (not by hand only), save `07_PowerBI\TalentIQ.pbix`, export PDF to `07_PowerBI\exports\TalentIQ_report.pdf`, then
  `python tools\verify_powerbi_export.py 07_PowerBI\exports\TalentIQ_report.pdf --sales <card value> --overtime <card value>`.
- **Acceptance:** `07_PowerBI/verification.json` status `verified`; all 6 pages render; slicers filter both facts; page 6 is clearly labelled synthetic.
- **Evidence:** verification.json, the PDF, page PNGs (auto-generated), any generator fixes committed (the `.pbix` stays local: it embeds data and your path); register rows W12/W13.
- **Hand-off to Shambhavi:** open a PR with `verification.json`, the PDF and the page PNGs; send the `.pbix` to Shambhavi **privately** (Teams/OneDrive, not Git) because the submission package needs it. Shambhavi then has the deck and summary regenerated with your screenshots and builds the package.

## J2 (bonus): run the medallion pipeline in Fabric
- **Files:** `fabric/notebooks/*.ipynb`, `fabric/run_local.py` (local reference), `fabric/local_parity_results.csv`
- **Steps:** in workspace TalentIQ: Import > Notebook > upload the 4 .ipynb files; attach `talentiq_lh` as default Lakehouse to each; run nb01 (downloads and hash-checks the raw CSV into Files/raw), nb02, nb03.
- **Acceptance:** Lakehouse Tables show bronze_*, silver_*, gold_* Delta tables; nb03 prints n=1470, leavers=237, rate=16.12; SQL analytics endpoint query `SELECT COUNT(*) FROM gold_fact_workforce_snapshot` returns 1470.
- **Evidence:** screenshots of the Lakehouse tables and notebook outputs; the SQL endpoint query result; a short note in `fabric/FABRIC_RUN_LOG.md`.

## J3 (bonus): extend Fabric to risk scores and the synthetic demo
- Write nb04 to load `data/gold/fact_retention_risk.csv` and `data/gold/demo_*.csv` (upload to Files/gold or fetch from the GitHub repo) into Delta tables, keeping `is_synthetic`. **Acceptance:** row counts 1470 and 4115/8; demo tables stay prefixed `demo_`.

## J4 (bonus): Power BI on Fabric
- Build a Direct Lake (or import) semantic model on the gold_ tables, reuse the DAX in `TalentIQ_Measures.dax`, recreate or publish the report to the TalentIQ workspace.
- **Acceptance:** the same KPI values as SQL q01 (1,470 / 237 / 16.1%); screenshot of the published report. Do not share publicly.

## J5 (bonus): orchestration and lineage
- Data pipeline in Fabric running nb01 -> nb02 -> nb03; capture the workspace lineage view screenshot for the Data Lineage bonus.


## GitHub workflow (public repo `ShamScripts/TalentIQ`)
1. Accept the collaborator invitation from Shambhavi (GitHub > Settings > Collaborators). The repo is **public** (instructor review and portfolio): everything you push, including commit messages, is visible to anyone.
   History was rewritten on 3 Dec 2026 to remove personal data. If you cloned before that, delete the old clone and clone again; never push from an old clone.
2. Clone and switch to your branch (PowerShell):
```powershell
git clone https://github.com/ShamScripts/TalentIQ.git
cd TalentIQ
git switch feature/jessica-powerbi-fabric
py -3.13 -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
python run_all.py          # must end with ALL STEPS OK before you change anything
```
3. Work in small commits on `feature/jessica-powerbi-fabric`; push with `git push`. CI runs on every push (Linux + Windows); keep it green.
   **Before every commit:** `python tools/check_frozen.py`. It must report `FROZEN: 0`. A plain `python run_all.py` rewrites about 20 frozen files with run-specific noise (batch IDs, timings, model bytes); discard it with `python tools/check_frozen.py --restore`. If you believe a frozen file has a real bug, open an issue or a separate bug-fix PR for Shambhavi instead of changing it on your branch.
4. Open a pull request into `main` when a task meets its acceptance criteria; Shambhavi reviews and merges. Do not push to `main` directly.
5. Never commit `.env`, `.streamlit/secrets.toml`, keys, passwords, `.pbix` files over 50 MB, or any employer or real employee data. Also keep out personal emails, Fabric or Power BI workspace IDs and links, and local paths containing your username (for example in the PBIP `DataFolder`: set it in Desktop, do not commit it). Run `git diff --staged` before every commit.

## Exact deliverables checklist
| ID | Deliverable | Path | Done when |
|---|---|---|---|
| J1 | Verified Power BI report (**mandatory**) | `07_PowerBI/verification.json`, `07_PowerBI/exports/TalentIQ_report.pdf`, `07_PowerBI/exports/page-*.png` | status `verified`; PR merged by 3 Dec |
| J1b | Generator fixes (if any load errors) | `07_PowerBI/build_pbip.py` | PBIP opens without errors after regeneration |
| J2 | Fabric medallion run | `fabric/FABRIC_RUN_LOG.md` + screenshots in `00_Project_Management/evidence/jessica/` | nb03 shows 1470 / 237 / 16.12 in Fabric; SQL endpoint count 1470 |
| J2b | Lakehouse schemas | `fabric/notebooks/_common.py` (`save()` writes to bronze/silver/gold schemas) | Local parity still OK (`python fabric/run_local.py`) |
| J3 | Risk + synthetic demo in Fabric | `fabric/notebooks/nb04_risk_and_demo.py/.ipynb` | Counts 1470, 4115, 8; synthetic flag preserved |
| J4 | Power BI on Fabric | report in workspace TalentIQ (not shared publicly) | KPIs equal SQL q01 |
| J5 | Lineage evidence | screenshot of workspace lineage view | Saved in evidence folder |
| J6 | Benchmark ingestion | Done in core (`02_Data_Engineering/load_benchmarks.py`, `04_SQL_Analytics/08_*.sql`, `09_*.sql`) | Nothing to do |
| J7 | (After J1) Power BI "External context" page | `07_PowerBI/build_pbip.py` adding `data/gold/benchmark_jolts_rate.csv`, `benchmark_jolts_series.csv`, `benchmark_uci_absence.csv` as separate tables with **no relationships** to IBM tables | JOLTS annual quits (2025 total nonfarm 24.2, from `q23`) and UCI duration profile (`q21`) match the SQL outputs; caveat text box on the page; source credits "U.S. Bureau of Labor Statistics" and "UCI, CC BY 4.0"; no BLS logo |
| J8 | (After J2) Benchmarks in Fabric | Lakehouse `benchmark` schema with the two committed extracts | Row counts equal DuckDB; no joins to IBM tables |

## J7 and J8 notes
Read `10_Documentation/12_External_Benchmarks.md` first. The benchmark tables are context only: never relate them to `dim_employee` or the facts, and never put them on a page without the comparability caveat. Skip both if J1 is not finished; J1 is the only mandatory item.

## Dependencies
Power BI Desktop (latest), Python 3.13 env from `requirements.txt`; Fabric trial capacity (expires ~31 Jan 2027).

## Viva preparation
How DAX measures map to SQL definitions; why no date dimension; Direct Lake vs import; how parity was checked; what Fabric adds over the local DuckDB build.
