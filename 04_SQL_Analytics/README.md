# SQL analytics: what the counts mean

| Count | What it is |
|---|---|
| **9 SQL scripts** | `01_ddl.sql` to `09_benchmarks_jolts.sql`: schema, loads, validation, analytics, risk load, synthetic module, benchmarks |
| **28 query outputs** | `output/q*.csv`: 20 for the IBM core and the synthetic training module (`05_analytics.sql`, `07_training_demo.sql`; q01-q20) and 8 for the external benchmarks (`08_benchmarks_uci.sql`, `09_benchmarks_jolts.sql`) |
| **28 data-quality checks** | `04_validation.sql`, results in `output/dq_results.csv` (27 pass, 1 informational, 0 fail). A different 28 from the query outputs |
| **29 CSV files** | the 28 query outputs plus `dq_results.csv`; `benchmark_status.json` is a status file, not a query |

Known cosmetic issue: the benchmark outputs reuse the numbers q18-q20 (`q18_uci_absence_by_month.csv` alongside `q18_training_demo_kpis.csv`). File names, not numbers, identify each output; renumbering is deferred until after submission to avoid changing paths that documents and tests reference.
