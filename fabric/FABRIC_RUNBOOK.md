# Fabric runbook (owner: Shambhavi Jha, reassigned from Jessica on 4 Dec 2026)

Bonus deliverable: it is not one of the 13 mandatory deliverables. Do it only after the mandatory items are submitted-ready.
Uses the existing workspace `TalentIQ` and Lakehouse `talentiq_lh` on Shambhavi's BITS account (active trial). Never commit workspace links, IDs or the account email.

## Before you start
- Local proof: `python fabric/run_local.py` prints `PARITY OK` (re-verified 4 Dec 2026: 7/7 tables, 1470 / 237 / 16.12).
- Files needed from the repo: `fabric/notebooks/*.ipynb` (and, only as a fallback, `01_Raw_Datasets/ibm_hr_attrition/emp_attrition.csv`).

## Steps (about 30 minutes)
1. Nothing to upload: nb01 downloads the CSV from IBM's GitHub into `Files/raw/` and checks its SHA-256. (If the download is blocked, upload `emp_attrition.csv` to `Files/raw/` in `talentiq_lh` yourself; nb01 then only checks the hash.)
2. Workspace > **Import** > Notebook > From this computer: import `_common.ipynb`, `nb01_bronze_ingest.ipynb`, `nb02_silver.ipynb`, `nb03_gold.ipynb`.
3. Open each notebook, click **Add Lakehouse** (left pane) > Existing > `talentiq_lh`. In nb01-nb03 the first cell runs `%run _common`.
4. Run `nb01_bronze_ingest` > Run all. Expect: `raw file verified a5c31e38...7659`, then six bronze tables (`bronze_hrms`, `bronze_payroll`, `bronze_performance_reviews`, `bronze_engagement_survey`, `bronze_training_records`, `bronze_exit_data`) each printed with 1470 rows.
5. Run `nb02_silver` > Run all. Expect: every data check prints `PASS` (the notebook stops if any fails).
6. Run `nb03_gold` > Run all. Expect the last cell: `Row(n=1470, leavers=237, rate=16.12, sat=2.721)` (the notebook asserts these values).
7. Lakehouse > **SQL analytics endpoint** > New SQL query: `SELECT COUNT(*) FROM gold_fact_workforce_snapshot;` expect 1470.
8. Workspace > **Lineage view**.

## Evidence (save without your email, workspace URL or IDs visible; crop if needed)
Save to `00_Project_Management/evidence/shambhavi/fabric/`:
- `01_nb03_result.png` (step 6 output), `02_sql_endpoint_count.png` (step 7), `03_lineage.png` (step 8), `04_tables.png` (Lakehouse table list).
Then fill in `fabric/FABRIC_RUN_LOG.md` (date, runtime, the three printed results) and commit both on `feature/shambhavi-core-integration`.

## If something fails
- `%run _common` fails with `Not supported language`: delete the markdown cell at the top of the imported `_common` notebook in Fabric, then rerun (seen 5 Dec).
- `%run _common` not found: import `_common.ipynb` into the same workspace first.
- Download or file-not-found error: upload the CSV to `Files/raw/emp_attrition.csv` in the attached Lakehouse and rerun.
- Hash mismatch: re-download the CSV from the repo (raw file, not opened and re-saved in Excel).
- Paste the error to Claude; fixes go into `fabric/notebooks/*.py`, then `python fabric/build_ipynb.py` and `python fabric/run_local.py` must still print `PARITY OK`.

## If Spark fails with `TooManyRequestsForCapacity` (HTTP 430)
This means no Spark cores were free on the trial capacity. It is not a code error. Note that the Lakehouse **Load to Tables** button also runs on Spark, so it fails the same way.
1. **Free the cores first.** Open the **Monitoring hub**, cancel every running or idle notebook session (including ones from earlier attempts), close other notebook tabs, wait 10 to 15 minutes, then run the notebooks **one at a time**. Parallel runs and idle "zombie" sessions are the usual cause.
2. **Spark-free fallback (Warehouse + T-SQL):**
   a. Upload `data/gold/*.parquet` (the 8 star-schema files) to `talentiq_lh` > Files > `gold/`.
   b. Workspace > New item > **Warehouse** `talentiq_wh`.
   c. New SQL query: paste `fabric/warehouse/01_load_gold_warehouse.sql`, replace `<workspace>` and `<lakehouse>` in the OneLake URLs, run. It creates and loads all 8 tables with `COPY INTO` (OneLake source is a Fabric preview feature), then prints row counts and the headline KPIs.
   d. Expect `1470 / 237 / 16.12`. Save a screenshot as evidence.
   e. The Warehouse has its own semantic model and appears in lineage, so steps 7 and 8 above apply to it.
3. Record honestly which route was used. Gold loaded through the Warehouse shows Fabric storage, SQL and lineage; it does **not** show the Spark Bronze and Silver notebooks running in Fabric (those remain verified locally only).

## Optional after this (only if time remains)
J3 risk and demo tables, J4 Power BI on Fabric, J8 benchmarks: see the task table in `Handover_Jessica_PowerBI_Fabric.md` (now owned by Shambhavi).
