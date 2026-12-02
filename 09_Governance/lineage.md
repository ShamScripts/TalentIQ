# Data Lineage

```
emp_attrition.csv (sha256-verified)
  -> ingest_bronze.py -> data/bronze/{hrms,payroll,performance_reviews,engagement_survey,training_records,exit_data}.parquet (+ _manifest.json)
  -> 02_load_bronze_silver.sql -> bronze.* (copies) -> silver.employee | silver.payroll | silver.performance | silver.training | silver.exit
  -> 04_validation.sql -> gold.dq_results (gate)
  -> 03_load_gold.sql -> gold.dim_* , gold.fact_workforce_snapshot
  -> run_pipeline.py -> data/gold/*.csv|parquet (Power BI import) ; data/silver/employee_model_base.parquet (ML input)
  -> 03_ml_attrition_model.ipynb -> artifacts/attrition_model.joblib, retention_risk_scores_oof.csv, ml_metrics.json
  -> 06_load_risk.sql -> gold.fact_retention_risk -> data/gold/fact_retention_risk.csv
  -> 05_analytics.sql -> 04_SQL_Analytics/output/*.csv
  -> insights_engine.py -> 08_AI_Insights/facts.json -> insights.json, AI_Insights_Report.md
  -> build_docs.py -> 10_Documentation/*.md, 09_Governance/*.md
  -> build_pbip.py -> 07_PowerBI/TalentIQ (PBIP: TMDL model + PBIR report)
```
Field-level lineage: `03_Data_Modelling/Source_to_Target_Mapping.xlsx`.
