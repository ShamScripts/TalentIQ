# Microsoft Fabric run log

## 5 Dec 2026: Spark route, completed in Fabric (Shambhavi Jha's BITS account, existing free trial)

No capacity was purchased; the trial showed 57 days left. Notebooks were imported from `fabric/notebooks/*.ipynb` (commit dbb773c) into the existing `TalentIQ` workspace and run one at a time against the Lakehouse `talentiq_lh`, stopping each Spark session before the next. The Lakehouse was empty before this run (the tables reported on 4 Dec were not present in this workspace).

| Step | Result in Fabric | Evidence |
|---|---|---|
| nb01 Bronze | Raw CSV downloaded from IBM's GitHub and SHA-256 verified (`a5c31e38...b3be7659`); 6 Bronze Delta tables, 1,470 rows each; 20/20 Spark jobs succeeded | `00_Project_Management/evidence/shambhavi/fabric/01a_*.jpg`, `01b_*.jpg` |
| nb02 Silver | All 5 Silver checks PASS (rows = 1470, unique employee, decoded labels non-null, attrition decoded, role tenure <= company tenure) | `02_nb02_silver_checks.jpg` |
| nb03 Gold | Star schema built; notebook assertion passed: `Row(n=1470, leavers=237, rate=16.12, sat=2.721)`, identical to the local DuckDB warehouse | `03_nb03_gold_kpis.jpg` |
| Lakehouse tables | 6 Bronze, 5 Silver and 7 Gold Delta tables listed | `04_lakehouse_tables.jpg` |
| Lineage view | Lakehouse linked to the three pipeline notebooks and its SQL analytics endpoint | `05_lineage.jpg` |
| SQL analytics endpoint | **Not verified**: immediately after the load the endpoint still reported "empty" (metadata sync pending); no query was run | none |

### Issue found and handled
`%run _common` first failed with `ArgumentException: Not supported language`. Deleting the markdown cell from the imported `_common` notebook in Fabric fixed it (Fabric's `%run` rejected that cell). The repository copy is unchanged; the runbook notes the workaround.

### Not done
Risk and synthetic-demo tables, benchmarks and Power BI on Fabric (optional items J3, J4, J8); the Warehouse/T-SQL fallback was not needed.
