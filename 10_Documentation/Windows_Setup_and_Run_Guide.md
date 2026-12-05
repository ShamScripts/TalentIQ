# Windows setup, run and troubleshooting guide

Tested target: Windows 10/11, PowerShell, Python 3.13 (64-bit). Run every command from the **repository root** (the folder containing `run_all.py`).

## 1. Install prerequisites (once)
- **Python 3.13** from python.org (tick "Add python.exe to PATH"). Check: `py -3.13 --version`.
- **Git** (optional but recommended) from git-scm.com.
- **Power BI Desktop** (Microsoft Store) for the dashboard.
- Node.js is only needed to rebuild the deck and executive summary (`node`), not to run the project.

## 2. Repository structure (what lives where)
| Folder | Contents |
|---|---|
| `01_Raw_Datasets` | Raw IBM CSV (hash-checked) |
| `02_Data_Engineering` | Bronze ingestion, pipeline runner, loaders, notebook 01 |
| `03_Data_Modelling` | Diagrams (`.dot` source, `.svg`/`.png`), source-to-target mapping |
| `04_SQL_Analytics` | DDL, loads, validation, 20 analytics queries, outputs (`output/*.csv`) |
| `05_EDA`, `06_Machine_Learning` | Executed notebooks, figures, model artifacts, metrics |
| `07_PowerBI` | PBIP project, generator, DAX, theme, guide, verification tool output |
| `08_AI_Insights` | Facts, insights, assistant evaluation |
| `09_Governance`, `10_Documentation` | Governance pack, reports, these guides |
| `11_Presentation`, `12_Final_Submission` | Deck, speaker script, executive summary |
| `app`, `src/talentiq` | Streamlit app and reusable Python package |
| `data`, `warehouse` | Generated Parquet/CSV layers and the DuckDB file (rebuilt by `run_all.py`) |
| `tests` | Automated tests |

## 3. Create the environment
```powershell
cd C:\path\to\TalentIQ
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m ipykernel install --user --name python3
$env:PYTHONUTF8 = "1"                  # UTF-8 mode for this session (run_all.py also sets it for child steps)
```

## 4. Rebuild everything and run the tests (Python, SQL, notebooks)
```powershell
python run_all.py
```
Expected: 11 steps, each printed with `>>`, ending in `ALL STEPS OK` (about 1-2 minutes). This runs the pipeline and all SQL,
executes the 4 notebooks headlessly, loads risk scores and the synthetic demo, rebuilds documents and runs `pytest`.

## 5. Run pieces individually
| Task | Command | Expected |
|---|---|---|
| Pipeline + SQL | `python 02_Data_Engineering\run_pipeline.py` | 28 checks: 27 PASS, 0 FAIL, 1 INFO |
| Any SQL query | `python tools\run_sql.py "SELECT COUNT(*) FROM gold.fact_workforce_snapshot"` | 1470 |
| A SQL file | `python tools\run_sql.py --file 04_SQL_Analytics\05_analytics.sql` | 13 result blocks |
| One notebook | `python tools\py2nb.py 05_EDA\02_eda.py` | writes the executed `.ipynb` |
| View notebooks | open the `.ipynb` in VS Code (Jupyter extension) or `pip install jupyterlab; jupyter lab` | |
| Tests | `python -m pytest -q tests` | all passed |
| Assistant evaluation | `python 08_AI_Insights\eval_assistant.py` | 42/42 passed |

## 6. Launch the Streamlit app
```powershell
streamlit run app\TalentIQ.py
```
Opens http://localhost:8501. Check the 8 pages; filter Department = Sales (headcount 446).

## 7. Power BI setup
```powershell
python 07_PowerBI\build_pbip.py "C:\path\to\TalentIQ\data\gold\"     # trailing backslash required
```
Open `07_PowerBI\TalentIQ\TalentIQ.pbip` in Power BI Desktop, then Home > Refresh. If prompted, enable the PBIP/PBIR preview options
(File > Options > Preview features). Then save `TalentIQ.pbix`, export the PDF to `07_PowerBI\exports\TalentIQ_report.pdf`, and run:
```powershell
python tools\verify_powerbi_export.py 07_PowerBI\exports\TalentIQ_report.pdf --sales 20.6 --overtime 30.5
```
(Use the values you actually see on the cards.) `status: verified` updates the compliance tracker on the next build.

## 8. Microsoft Fabric (optional bonus; only after Power BI is verified)
1. Use a **university (BITS) or personal** Microsoft account, never the employer account. In a browser profile signed in only with that account, open https://app.fabric.microsoft.com and start the free Fabric trial if offered (no payment).
2. Create a workspace `TalentIQ` on trial capacity, then a Lakehouse `talentiq_lh`.
3. Upload `01_Raw_Datasets/ibm_hr_attrition/emp_attrition.csv` to Lakehouse Files (Bronze); the Fabric notebooks in `fabric/notebooks/` build the Silver/Gold Delta tables for Power BI.
If the tenant blocks trials or Fabric, record the exact message: that is the documented blocker.

## 9. Troubleshooting
| Symptom | Fix |
|---|---|
| `Activate.ps1 cannot be loaded` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then reopen PowerShell |
| `UnicodeDecodeError` / `UnicodeEncodeError` | `$env:PYTHONUTF8 = "1"`; all project code reads files as UTF-8 |
| `No such kernel named python3` | `python -m ipykernel install --user --name python3` |
| `IO Error: Could not set lock on file ... talentiq.duckdb` | Close Streamlit / other Python sessions using the warehouse, then rerun |
| `step failed: ... run_pipeline.py` with hash error | The raw CSV changed; restore it from Git (`git checkout -- 01_Raw_Datasets`) |
| Streamlit port in use | `streamlit run app\TalentIQ.py --server.port 8502` |
| Power BI: "file not found" on refresh | Transform data > Edit parameters > DataFolder must end with `\data\gold\` |
| Power BI cannot open the `.pbip` | Update Power BI Desktop; enable PBIR preview; record the exact error and share it with Shambhavi (integration owner) |
| Very long paths | Keep the repo near the drive root, e.g. `C:\TalentIQ` |
