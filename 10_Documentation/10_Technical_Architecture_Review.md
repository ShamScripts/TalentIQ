# Technical Architecture Review (pre-handover, 2 Dec 2026)

Scope: DuckDB/Parquet, schema and SQL, Fabric/Delta compatibility, scalability, RAG/AI, MLOps/deployment, security, dependencies, reproducibility.
Evidence: measured in the repository (sizes, timings, tests) unless marked as judgement. Principle applied: **no new databases or frameworks without a technical requirement.**

## Verdict summary
| Area | Verdict | Key action |
|---|---|---|
| DuckDB + Parquet | **Keep.** Right-sized for 1,470 rows; full rebuild ~56 s including notebooks; warehouse build alone ~7.5 s | Done: warehouse file untracked from Git (was 12.6 MB, committed 8 times); app bootstraps it |
| Star schema and SQL | **Keep**, two weaknesses noted (surrogate keys, full reload) | Document; fix only if incremental loads are added |
| Fabric / Delta | **Compatible** (exact local Spark parity, 7/7 tables) | Prefer Lakehouse schemas over table-name prefixes (Jessica J2) |
| Scalability | Adequate to ~10^6 rows with the same design; three hotspots listed | Not needed for capstone |
| RAG / AI | **Keep TF-IDF + JSON/joblib index; do not add a vector database** | Unify the two LLM code paths (Siddhi S2) |
| MLOps | **Keep JSON registry + monitor; MLflow unnecessary at this scale** | Scheduled monitor after push (Siddhi S4) |
| Deployment | Docker + Streamlit Cloud configs present; not executed | Deploy privately after CI is green |
| Security / dependencies | Secrets templates, scans, pinned versions; no hash-locked install; Actions pinned by tag | Add `pip-audit` to CI (Siddhi S4) |
| Reproducibility | Deterministic: identical facts across clean rebuilds; tag v1.1.0 | Windows proof pending CI/S0 |

## 1. DuckDB and Parquet
- **Fit:** embedded, zero-ops, SQL-complete (window MEDIAN, FK constraints), reads Parquet natively. A server database (Postgres, SQL Server) would add operations cost with no benefit for an analytical, single-writer workload of this size. **No change.**
- **Weakness fixed:** the 12.6 MB `.duckdb` binary was committed (8 versions, most of the 22 MB `.git`). It is a deterministic build artifact, so it is now ignored; `src/talentiq/bootstrap.py` builds it on first app start (7.5 s) and `run_all.py`/CI build it from source.
- **Remaining:** Gold CSVs and Parquet are committed because Power BI (CSV import) and Streamlit Cloud read them. Acceptable at < 1 MB; at larger scale publish them as release assets instead.
- **Concurrency:** DuckDB allows one writer. Rebuilding while the Streamlit app holds read connections can fail with a lock error (documented in the Windows guide). Acceptable for a local prototype.

## 2. Schema and SQL
- Star schema, declared grain, FK constraints, RI re-checked (DQ24). The junk dimension and the conformed keys on `fact_retention_risk` are deliberate (slicers filter both facts).
- **Weakness: surrogate keys from `ROW_NUMBER()`** are stable only for full reloads of the same snapshot. With incremental or multi-snapshot loads, keys would shift. Fix if historical data is added: a persistent key map table or hash keys (`md5(employee_number)`), plus SCD2 on `dim_employee`.
- **Weakness: full truncate-and-reload.** Correct for a single snapshot; with periodic snapshots use `MERGE`/`INSERT ... ON CONFLICT` (DuckDB) or Delta `MERGE` (Fabric) and add a `snapshot_date` and a real date dimension.
- **SQL performance:** all queries run in milliseconds; validation uses scalar subqueries over small tables. No indexes are needed (DuckDB is columnar with zone maps). Do not add indexes or materialized views now.
- Denormalised `attrition_flag` in the risk fact exists for back-testing only and is documented.

## 3. Fabric Lakehouse and Delta Lake compatibility
- The Spark notebooks reproduce the DuckDB Gold layer exactly (row counts, columns, values; `fabric/local_parity_results.csv`). Two dialect differences were found and fixed during the port: Spark decimal arithmetic in `satisfaction_index` and `internal_pay_ratio` (now DOUBLE), and window median (`percentile(x, 0.5)` in Spark vs `MEDIAN` in DuckDB).
- **Recommendation:** the Lakehouse was created with schemas enabled; use `bronze`, `silver`, `gold` schemas instead of the `bronze_`/`silver_`/`gold_` name prefixes when running in Fabric (small change in `save()`).
- `saveAsTable` with overwrite keeps Delta history (time travel), which is useful lineage evidence.
- The notebook downloads the raw file from IBM's GitHub; if the tenant blocks outbound internet, upload the CSV to `Files/raw/` manually (same hash check applies).
- At scale, replace exact `percentile` with `percentile_approx` and partition Silver/Gold by snapshot date.

## 4. Data engineering scalability (judgement, with the hotspots identified in code)
| Hotspot | Current | At 10^5-10^6 rows |
|---|---|---|
| Synthetic training generator | Python loop per employee | Vectorise with NumPy (seconds instead of minutes) |
| Assistant / app queries | New read-only DuckDB connection per query, results cached in-process | Fine; add a connection pool only if needed |
| Model training | scikit-learn in memory | Fine to ~10^6 rows; Spark ML only beyond that |
| Notebook execution in `run_all.py` | Re-executes 4 notebooks (~40 s of the 56 s) | Add a `--fast` mode that skips notebooks when inputs are unchanged |

## 5. RAG and AI integration architecture
- **Do not add a vector database** (Chroma, FAISS server, pgvector). The corpus is 17 documents and 129 chunks; a TF-IDF matrix in a joblib file retrieves in milliseconds. If dense embeddings are added, store them in the same joblib/NumPy file.
- **Resolved 4 Dec 2026 (PR #2):** `LLMPlanner` now passes every call through `llm.LLMClient` governance (budget, identifier guard); pip-audit runs in CI. Original finding kept below for the record.
- **Weakness: two LLM code paths.** `assistant.LLMPlanner` calls the Anthropic SDK directly, while `talentiq.llm.LLMClient` holds the budget, dry-run and identifier guards. Route the planner through `LLMClient` so every live call is governed (Siddhi S2).
- **Strength:** numeric validation and refusal guardrails sit outside the model, so they apply to any provider.
- Prompt-injection surface is low: the RAG corpus is the team's own documents and tool outputs are aggregates. Keep it that way (no user-uploaded documents in the index without review).

## 6. MLOps and deployment readiness
- **Model registry** (JSON with artifact, training-data and source hashes) is sufficient. **MLflow is not required** at one model and one dataset; add it only if experiments multiply.
- Retraining is deterministic in metrics; the joblib bytes can differ between builds, so the registry is regenerated in each build and the monitor checks the artifact against it.
- **Monitoring:** PSI drift + integrity check, with a weekly workflow (not executed until pushed). No outcome-based performance monitoring is possible without new labelled data.
- **Deployment:** Dockerfile (python:3.13-slim) and Streamlit Cloud guide exist; neither has been executed. The app needs no secrets.

## 7. Security, dependency management and reproducibility
- **Secrets:** `.env.example` and `secrets.toml.example` contain no values; real files are git-ignored; a secret scan runs in tests and CI. LLM calls are off by default and block employee identifiers.
- **Data:** fictional, public, ODbL 1.0 (see `DATA_SOURCES.md`). The repository is public; it contains no personal data, credentials or local machine paths. The PBIP `DataFolder` parameter ships with a neutral placeholder (`C:\TalentIQ\data\gold\`) that each user changes in Power BI Desktop.
- **Dependencies:** exact versions pinned in `requirements.txt` (pip). Not hash-locked; transitive versions can drift. Recommendation: add `pip-audit` to CI and generate a lock file with `pip-compile` (pip-tools) or `uv pip compile`; do not switch package managers now.
- **Optional dependencies, not required for the core build:** PySpark (local Fabric parity), Playwright (screenshots), Node.js (deck and summary generators), Graphviz (diagram rendering). Documented in the Windows guide; not in `requirements.txt` by design.
- **GitHub Actions** use version tags (`@v4`, `@v5`); pinning to commit SHAs is stricter but optional for a private student repo.
- **Reproducibility:** fixed seeds; hash-gated raw input; identical `facts.json` across clean rebuilds; tag `v1.1.0`. Windows execution is not yet evidenced (CI after push, and Siddhi S0).

## Technologies reviewed as unnecessary or optional
| Technology | Status | Reason |
|---|---|---|
| LightGBM | Keep | Used as a genuine candidate in model selection; documented result |
| PySpark | Optional (dev only) | Needed only to test Fabric notebooks locally |
| Playwright | Optional | Screenshots only |
| jsonschema/referencing | Keep | PBIR schema validation |
| PyMuPDF | Keep | Cross-platform PDF verification for Power BI exports |
| Vector DB, MLflow, Airflow, Postgres | **Do not add** | No requirement at this scale |
