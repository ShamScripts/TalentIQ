# D04 Data Quality Report | TalentIQ

Executed by `02_Data_Engineering/run_pipeline.py` running `04_SQL_Analytics/04_validation.sql` against DuckDB. Batch `70038d57-52af-4925-a85c-c6d5e8d065d5`,
ingested 2026-12-03T13:01:13+00:00 UTC. Raw evidence: `04_SQL_Analytics/output/dq_results.csv`; negative tests in notebook 01.

## 1. Source profile
| Item | Value |
|---|---|
| File | `01_Raw_Datasets/ibm_hr_attrition/emp_attrition.csv` |
| Source URL | https://raw.githubusercontent.com/IBM/employee-attrition-aif360/master/data/emp_attrition.csv |
| SHA-256 (verified before every load) | `a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659` |
| Rows x columns | 1470 x 35 |
| Missing values | 0 cells |
| Fully duplicated rows | 0 |
| Target balance | 237 leavers / 1,470 (16.1%) |
| Logical extracts landed | hrms (21 cols), payroll (7 cols), performance_reviews (3 cols), engagement_survey (5 cols), training_records (2 cols), exit_data (2 cols) |

## 2. Results summary
**27 PASS, 0 FAIL, 1 INFO** across 28 checks covering row reconciliation,
uniqueness, completeness, allowed values, ranges, cross-field tenure consistency, referential integrity and metric reconciliation.

| check_id   | layer   | check_type            | check_name                                                                       |   failed_records | status   |
|:-----------|:--------|:----------------------|:---------------------------------------------------------------------------------|-----------------:|:---------|
| DQ01       | bronze  | reconciliation        | Row count bronze.hrms = 1470                                                     |                0 | PASS     |
| DQ02       | bronze  | reconciliation        | Row count equal across all 6 extracts                                            |                0 | PASS     |
| DQ03       | gold    | reconciliation        | Row count fact = silver.employee                                                 |                0 | PASS     |
| DQ04       | silver  | uniqueness            | EmployeeNumber unique in silver.employee                                         |                0 | PASS     |
| DQ05       | bronze  | uniqueness            | No fully duplicated HRMS rows                                                    |                0 | PASS     |
| DQ06       | silver  | completeness          | No NULLs in silver.employee (incl. decoded labels)                               |                0 | PASS     |
| DQ07       | silver  | completeness          | No NULLs in silver.payroll                                                       |                0 | PASS     |
| DQ08       | silver  | completeness          | No NULLs in silver.performance (incl. labels)                                    |                0 | PASS     |
| DQ09       | silver  | allowed_values        | Attrition decoded to 0/1 (no unmapped values)                                    |                0 | PASS     |
| DQ10       | silver  | allowed_values        | Department in 3 known values                                                     |                0 | PASS     |
| DQ11       | silver  | allowed_values        | Gender in (Female, Male)                                                         |                0 | PASS     |
| DQ12       | silver  | allowed_values        | OverTime in (Yes, No)                                                            |                0 | PASS     |
| DQ13       | silver  | range                 | Likert items within 1-4                                                          |                0 | PASS     |
| DQ14       | silver  | range                 | Education 1-5, JobLevel 1-5, StockOptionLevel 0-3                                |                0 | PASS     |
| DQ15       | silver  | range                 | Age between 18 and 70                                                            |                0 | PASS     |
| DQ16       | silver  | range                 | MonthlyIncome > 0                                                                |                0 | PASS     |
| DQ17       | silver  | range                 | PercentSalaryHike between 0 and 100                                              |                0 | PASS     |
| DQ18       | silver  | range                 | TrainingTimesLastYear between 0 and 52                                           |                0 | PASS     |
| DQ19       | silver  | consistency           | YearsInCurrentRole <= YearsAtCompany                                             |                0 | PASS     |
| DQ20       | silver  | consistency           | YearsSinceLastPromotion <= YearsAtCompany                                        |                0 | PASS     |
| DQ21       | silver  | consistency           | YearsWithCurrManager <= YearsAtCompany                                           |                0 | PASS     |
| DQ22       | silver  | consistency           | YearsAtCompany <= TotalWorkingYears                                              |                0 | PASS     |
| DQ23       | silver  | consistency           | TotalWorkingYears <= Age - 14                                                    |                0 | PASS     |
| DQ24       | gold    | referential_integrity | Every fact row has a valid employee/department/role/level/tenure/pattern key     |                0 | PASS     |
| DQ25       | gold    | consistency           | Every employee in exactly one tenure band                                        |                0 | PASS     |
| DQ26       | gold    | reconciliation        | Leavers in Gold fact = leavers in Silver exit                                    |                0 | PASS     |
| DQ27       | gold    | reconciliation        | Total monthly payroll Gold = Silver                                              |                0 | PASS     |
| DQ28       | bronze  | profiling             | Constant columns detected (EmployeeCount, Over18, StandardHours) - informational |                3 | INFO     |

## 3. Do the checks work? Negative tests
A suite that only ever passes proves little. Notebook 01 copies Silver into a temporary database, injects defects and confirms detection:
2 rows with role tenure > company tenure (caught by DQ19 logic), 1 duplicate employee (DQ04), 1 invalid OverTime value (DQ12). All detected.
The Power BI report JSON is separately validated against Microsoft's published PBIR schemas, and the validator is shown to reject an injected error.

## 4. Issues found and resolutions
| # | Issue | Evidence | Resolution |
|---|---|---|---|
| 1 | Three constant columns (EmployeeCount = 1, Over18 = 'Y', StandardHours = 80) | DQ28 | Kept in Bronze for lineage; dropped from Silver/Gold |
| 2 | DailyRate, HourlyRate, MonthlyRate are undocumented and do not reconcile with MonthlyIncome | Profiling, STTM | Kept in Silver with `_undocumented` suffix; excluded from Gold and the model |
| 3 | Coded values (Education 1-5, Likert 1-4, BusinessTravel tokens) are not human readable | Source | Decoded in Silver; unmapped values would surface as NULLs and fail DQ06/DQ08 |
| 4 | PerformanceRating has only values 3 and 4 | Profiling | Kept, but flagged as low-information; it is not used to claim performance effects |
| 5 | No dates anywhere in the source | Profiling | No date dimension; attrition reported as a snapshot proportion, not annual turnover |
| 6 | No training outcomes and no external pay benchmark | Profiling | Training effectiveness and salary competitiveness reported as not measurable |
| 7 | All "source systems" come from one file | Design | Logical split disclosed everywhere; no cross-dataset joins by arbitrary ID |

No records were removed or imputed: the source has no nulls, duplicates or range violations.

**Data note.** All results use the IBM HR Analytics Employee Attrition & Performance dataset: a *fictional* dataset created by IBM data scientists (1,470 employees, 35 fields, one undated snapshot), licensed ODbL 1.0 / DbCL 1.0. It is not real employee data, and no confidential employer data was used.
