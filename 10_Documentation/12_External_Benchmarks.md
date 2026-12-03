# External benchmarks: UCI Absenteeism at Work and BLS JOLTS

Approved by the team on 3 December 2026, subject to source and licence verification. This module adds **real-world context** to the IBM core. It does not change the IBM warehouse, the attrition model or any existing result.

## Design rules

1. **Separate schema.** Both sources load into `benchmark` in DuckDB (`benchmark.uci_absence`, `benchmark.jolts_series`, `benchmark.jolts_rate`).
2. **Never joined to IBM employees and never used as model features.** Enforced by data-quality checks BU03 and BJ06 (no IBM keys in the schema) and by `tests/test_benchmarks.py` (no reference to benchmarks in the model code).
3. **Data minimisation.** The UCI file contains health and lifestyle details about real (de-identified) workers. These are dropped before anything is stored or committed: reason for absence (disease category), weight, height, body mass index, social drinker, social smoker, number of children, pets, education, transport expense and disciplinary failure. The source worker ID is replaced by a sequential pseudonym and age is banded. Check BU02 fails the build if any of these fields reappears.
4. **Context, not norms.** UCI describes one courier company in Brazil (2007 to 2010). JOLTS describes the U.S. labour market. Neither is a target for the fictional IBM organisation.
5. **Optional for the core build.** If the files are not present, `load_benchmarks.py` reports "awaiting manual download" and the rest of the build is unaffected. If they are present, every check must pass.

## Source verification

| Source | Verified | Licence | Evidence |
|---|---|---|---|
| UCI Absenteeism at Work | 3 Dec 2026, official UCI dataset page | CC BY 4.0 | Page states 740 instances, July 2007 to July 2010, creators Andrea Martiniano and Ricardo Ferreira, DOI 10.24432/C5X882, licence CC BY 4.0. Downloaded file SHA-256 `89ecdfed5f107bb9...`; minimised file reconciles to it (740 rows, 36 workers, 5,124 hours, row-by-row equal); see `01_Raw_Datasets/uci_absenteeism/_manifest.json` |
| BLS JOLTS | Pending (official page not yet opened in this session) | U.S. federal government work, expected public domain | To be confirmed at the BLS copyright notice before the extract is committed |

## Manual download (official sources only)

Save the files in `01_Raw_Datasets/external_downloads/` inside your clone (this folder is git-ignored).

**UCI Absenteeism at Work**
1. Open https://archive.ics.uci.edu/dataset/445/absenteeism+at+work and click **Download** (zip, about 0.3 MB). The direct file is https://archive.ics.uci.edu/static/public/445/absenteeism+at+work.zip
2. Extract `Absenteeism_at_work.csv` into `01_Raw_Datasets/external_downloads/`.

**BLS JOLTS** (BLS blocks scripted downloads; use a browser)
1. Open https://download.bls.gov/pub/time.series/jt/
2. Save `jt.series` and `jt.data.1.AllItems` into `01_Raw_Datasets/external_downloads/` (keep the exact names, no extension).
3. Programme page and notes: https://www.bls.gov/jlt/ ; copyright notice: https://www.bls.gov/opub/copyright-information.htm

Then run `python 02_Data_Engineering/load_benchmarks.py` (or `python run_all.py`). It writes the minimised and extracted files to `01_Raw_Datasets/uci_absenteeism/` and `01_Raw_Datasets/bls_jolts/` with hash manifests; commit those, never the raw downloads.

## What gets built

| Output | Content |
|---|---|
| `q18_uci_absence_by_month` | Records, hours and average hours by month of absence |
| `q19_uci_absence_by_weekday` | Same by weekday |
| `q20_uci_absence_by_service` | Hours per worker by length-of-service band |
| `q21_uci_absence_duration_profile` | Share of records and of hours by absence length |
| `q22_uci_benchmark_dq` | BU01 to BU07 |
| `q23_jolts_annual` | Annual quits, separations, layoffs and hires rates (sum of 12 monthly rates), 2015 onwards |
| `q24_jolts_latest` | Latest month per series |
| `q25_jolts_benchmark_dq` | BJ01 to BJ06 |
| `data/gold/benchmark_*.csv` | Tables for Power BI and the app |

JOLTS series (seasonally adjusted, national, percent of employment): total nonfarm quits (`JTS000000000000000QUR`), total separations (`...TSR`), layoffs and discharges (`...LDR`), hires (`...HIR`); quits for manufacturing (`JTS300000000000000QUR`), professional and business services (`JTS540099000000000QUR`) and health care and social assistance (`JTS620000000000000QUR`). The loader fails if any series ID is not found in `jt.series`, so a wrong code cannot pass silently.

## UCI results (one Brazilian courier company, 2007 to 2010; descriptive only)

Data-quality checks BU01 to BU05 and BU07: 0 failures. BU06 (informational): 3 records with month 0, excluded from the monthly view.

| Finding | Value | Source |
|---|---|---|
| Absence length | 85.6% of records are one working day or less (1 to 8 hours), but records over 24 hours are 3.8% of records and 34.2% of all hours lost | `q21` |
| Weekday | Monday has the most hours lost (1,489 h, 9.25 h per record); Thursday the fewest (553 h, 4.42 h per record) | `q19` |
| Length of service | Hours per worker are highest for 15+ years of service (186 h) and lowest for 5 to 9 years (91.5 h); groups are small (3 to 18 workers) | `q20` |
| Month | Highest average hours per record in July (10.96 h); lowest in February (4.08 h) | `q18` |

These describe 36 workers at one company. They are not norms and say nothing about the fictional IBM organisation. HR relevance: a few long absences can drive most lost time, so absence policy should look at both frequency and duration.

## Comparability caveats (must accompany any chart)

* IBM's 16.1% is the share of leavers in one undated snapshot of a fictional company. It is **not** an annual turnover rate and must not be ranked against JOLTS.
* JOLTS annual rates are sums of monthly rates; they include all quits and separations across the U.S. economy.
* UCI absence hours come from one company's records; month 0 rows (a source quirk) are excluded from the monthly view and counted by BU06.

## Impact on each layer

| Layer | Change | Owner |
|---|---|---|
| Warehouse | New `benchmark` schema; no change to `gold` | Shambhavi (done) |
| ML | None (enforced) | n/a |
| Power BI | Optional "External context" page reading `benchmark_*.csv`, with the caveats above on the page | Jessica (J7) |
| Fabric | Optional: same two CSVs into the Lakehouse `benchmark` schema | Jessica (J8, after J2) |
| Streamlit | Optional: benchmark panel on the Governance or Executive page, caveats shown | Siddhi (S7) |
