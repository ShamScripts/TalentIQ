# D06 Star Schema | TalentIQ

Diagram: `03_Data_Modelling/diagrams/03_star_schema.svg` (editable source `.dot`). DDL: `04_SQL_Analytics/01_ddl.sql`.

## Grain (declared before loading)
- `gold.fact_workforce_snapshot`: **one row per employee in the single, undated IBM snapshot** (1,470 rows).
- `gold.fact_retention_risk`: **one row per employee**, holding the out-of-fold model probability and band (1,470 rows).
Both facts share the same conformed dimensions, so one slicer filters both in Power BI.

## Tables
| Table | Type | Key | Rows | Notes |
|---|---|---|---|---|
| dim_employee | Dimension | employee_key (surrogate), employee_number (business key) | 1,470 | Demographics kept for description and fairness audit only |
| dim_department | Dimension | department_key | 3 | |
| dim_job_role | Dimension | job_role_key | 9 | Roles kept separate from department: 'Manager' exists in all three departments |
| dim_job_level | Dimension | job_level_key | 5 | level_band: Entry (1), Intermediate (2-3), Senior (4-5) |
| dim_tenure_band | Dimension | tenure_band_key | 5 | 0-1, 2-4, 5-9, 10-19, 20+ years; sort key for reporting |
| dim_work_pattern | Junk dimension | work_pattern_key | 6 | overtime x business_travel combinations |
| fact_workforce_snapshot | Fact | employee_key | 1,470 | Additive: headcount, attrition_flag; semi/non-additive: pay, tenure, survey scores |
| fact_retention_risk | Fact | employee_key | 1,470 | risk_probability, risk_band; attrition_flag kept only for back-testing |
| demo.dim_training_programme | Dimension (SYNTHETIC) | programme_key | 8 | Programme catalogue for the training-effectiveness demonstration |
| demo.fact_training_enrolment | Fact (SYNTHETIC) | enrolment_id | 4,115 | Grain: one row per enrolment. FKs: employee_key, department_key, programme_key. Never joined to the model |

## Design decisions
1. **Star, not snowflake.** Dimensions are small and flat; a star keeps DAX simple and fast.
2. **No date dimension.** The source has no dates; inventing hire or exit dates would fabricate history.
3. **Payroll, performance, survey and training share the employee grain**, so they are measures on one snapshot fact rather than separate facts at a fake grain.
4. **Derived measures** `internal_pay_ratio` (income / median of same role and level) and `satisfaction_index` (mean of three satisfaction items) are computed once in SQL and reused by Python and DAX.
5. **Referential integrity** is enforced by DDL foreign keys and re-checked (DQ24).
6. **Synthetic demo tables live in a separate `demo` schema** (`04_SQL_Analytics/07_training_demo.sql`) with their own grain (one row per enrolment)
   and 7 checks (TD01-TD07). They reuse the conformed employee and department dimensions so the Power BI department slicer works, and every row has `is_synthetic = TRUE`.

**Data note.** All results use the IBM HR Analytics Employee Attrition & Performance dataset: a *fictional* dataset created by IBM data scientists (1,470 employees, 35 fields, one undated snapshot), licensed ODbL 1.0 / DbCL 1.0. It is not real employee data, and no confidential employer data was used.
