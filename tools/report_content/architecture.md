## Overview

TalentIQ is built as one governed platform rather than a set of separate artefacts. A single raw file enters the system, is verified, refined through the medallion layers and modelled into a star schema; every downstream experience (SQL analytics, the attrition model, the Power BI dashboard, the web application and the assistant) reads the same Gold layer. This is why the same figure, for example the 16.1% attrition rate, is identical in the dashboard, the application, the presentation and this report.

| Layer | Technology |
|---|---|
| Ingestion and medallion layers | Python 3.13, DuckDB, Parquet; SHA-256 verified raw file |
| Warehouse | Star schema with 6 dimensions, a workforce snapshot fact and a retention-risk fact |
| Analytics and machine learning | SQL, pandas, scikit-learn, LightGBM, executed Jupyter notebooks |
| Business intelligence | Power BI project with a TMDL semantic model (27 DAX measures) and a 6-page report |
| Application | Streamlit and Plotly (8 modules) |
| Assistant | Rule-based planner over whitelisted, read-only tools, with cited document retrieval (hybrid BM25 and TF-IDF) |
| Quality and MLOps | pytest (71 tests), GitHub Actions on Ubuntu and Windows, PSI drift monitor, model registry |
| Cloud (bonus) | Microsoft Fabric PySpark notebooks; local Spark run matches DuckDB on 7 of 7 tables |

## Design choices

* **DuckDB and Parquet.** An embedded, SQL-complete engine is right-sized for 1,470 rows: it needs no server, rebuilds the whole warehouse in about a minute and stores every layer in an open columnar format. A server database would add operational cost with no analytical benefit at this scale.
* **Declared grain and conformed dimensions.** Both facts hold one row per employee, so the dashboard, the application and the model share the same dimensions and definitions.
* **Quality as a gate.** The data-quality checks run inside the pipeline. A failed check makes the pipeline exit with an error, which stops the full build and fails continuous integration, rather than producing a warning that can be ignored.
* **Portability to the cloud.** The same Bronze, Silver and Gold logic is implemented as Microsoft Fabric PySpark notebooks. A local Spark run matches DuckDB exactly, and the core pipeline also ran in a Fabric workspace with identical Gold KPIs (1,470 employees, 237 leavers, 16.12%).
* **Reproducibility.** A single command rebuilds everything from the raw file and runs all tests; continuous integration repeats this on Ubuntu and Windows on every change.

The architecture and the data flow are shown in Figures LANDFIG_ARCH and LANDFIG_FLOW.
