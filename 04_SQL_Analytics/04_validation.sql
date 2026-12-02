-- TalentIQ | 04_validation.sql | DuckDB
-- Data quality checks. Each row: a check and the number of failing records (0 = pass).
-- Executed by 02_Data_Engineering/run_pipeline.py; results saved to 04_SQL_Analytics/output/dq_results.csv

CREATE OR REPLACE TABLE gold.dq_results AS
WITH checks AS (
    -- Completeness / row reconciliation (expected 1,470 rows everywhere)
    SELECT 'DQ01' id, 'bronze' layer, 'Row count bronze.hrms = 1470' check_name, 'reconciliation' check_type,
           ABS((SELECT COUNT(*) FROM bronze.hrms) - 1470) failed UNION ALL
    SELECT 'DQ02','bronze','Row count equal across all 6 extracts','reconciliation',
           (SELECT MAX(c) - MIN(c) FROM (SELECT COUNT(*) c FROM bronze.hrms UNION ALL SELECT COUNT(*) FROM bronze.payroll
            UNION ALL SELECT COUNT(*) FROM bronze.performance_reviews UNION ALL SELECT COUNT(*) FROM bronze.engagement_survey
            UNION ALL SELECT COUNT(*) FROM bronze.training_records UNION ALL SELECT COUNT(*) FROM bronze.exit_data)) UNION ALL
    SELECT 'DQ03','gold','Row count fact = silver.employee','reconciliation',
           ABS((SELECT COUNT(*) FROM gold.fact_workforce_snapshot) - (SELECT COUNT(*) FROM silver.employee)) UNION ALL
    -- Uniqueness
    SELECT 'DQ04','silver','EmployeeNumber unique in silver.employee','uniqueness',
           (SELECT COUNT(*) - COUNT(DISTINCT employee_number) FROM silver.employee) UNION ALL
    SELECT 'DQ05','bronze','No fully duplicated HRMS rows','uniqueness',
           (SELECT COUNT(*) FROM (SELECT * EXCLUDE (_batch_id,_ingested_at_utc,_source_file,_source_sha256), COUNT(*) n
                                  FROM bronze.hrms GROUP BY ALL HAVING n > 1)) UNION ALL
    -- Nulls
    SELECT 'DQ06','silver','No NULLs in silver.employee (incl. decoded labels)','completeness',
           (SELECT COUNT(*) FROM silver.employee WHERE COLUMNS(*) IS NULL) UNION ALL
    SELECT 'DQ07','silver','No NULLs in silver.payroll','completeness',
           (SELECT COUNT(*) FROM silver.payroll WHERE COLUMNS(*) IS NULL) UNION ALL
    SELECT 'DQ08','silver','No NULLs in silver.performance (incl. labels)','completeness',
           (SELECT COUNT(*) FROM silver.performance WHERE COLUMNS(*) IS NULL) UNION ALL
    SELECT 'DQ09','silver','Attrition decoded to 0/1 (no unmapped values)','allowed_values',
           (SELECT COUNT(*) FROM silver.exit WHERE attrition_flag IS NULL) UNION ALL
    -- Allowed values
    SELECT 'DQ10','silver','Department in 3 known values','allowed_values',
           (SELECT COUNT(*) FROM silver.employee WHERE department NOT IN ('Sales','Research & Development','Human Resources')) UNION ALL
    SELECT 'DQ11','silver','Gender in (Female, Male)','allowed_values',
           (SELECT COUNT(*) FROM silver.employee WHERE gender NOT IN ('Female','Male')) UNION ALL
    SELECT 'DQ12','silver','OverTime in (Yes, No)','allowed_values',
           (SELECT COUNT(*) FROM silver.employee WHERE overtime NOT IN ('Yes','No')) UNION ALL
    SELECT 'DQ13','silver','Likert items within 1-4','range',
           (SELECT COUNT(*) FROM silver.performance WHERE NOT (job_involvement BETWEEN 1 AND 4 AND job_satisfaction BETWEEN 1 AND 4
              AND environment_satisfaction BETWEEN 1 AND 4 AND relationship_satisfaction BETWEEN 1 AND 4 AND work_life_balance BETWEEN 1 AND 4
              AND performance_rating BETWEEN 1 AND 4)) UNION ALL
    SELECT 'DQ14','silver','Education 1-5, JobLevel 1-5, StockOptionLevel 0-3','range',
           (SELECT COUNT(*) FROM silver.employee e JOIN silver.payroll p USING (employee_number)
            WHERE NOT (education_level BETWEEN 1 AND 5 AND job_level BETWEEN 1 AND 5 AND stock_option_level BETWEEN 0 AND 3)) UNION ALL
    -- Ranges
    SELECT 'DQ15','silver','Age between 18 and 70','range',
           (SELECT COUNT(*) FROM silver.employee WHERE age NOT BETWEEN 18 AND 70) UNION ALL
    SELECT 'DQ16','silver','MonthlyIncome > 0','range',
           (SELECT COUNT(*) FROM silver.payroll WHERE monthly_income <= 0) UNION ALL
    SELECT 'DQ17','silver','PercentSalaryHike between 0 and 100','range',
           (SELECT COUNT(*) FROM silver.payroll WHERE percent_salary_hike NOT BETWEEN 0 AND 100) UNION ALL
    SELECT 'DQ18','silver','TrainingTimesLastYear between 0 and 52','range',
           (SELECT COUNT(*) FROM silver.training WHERE training_times_last_year NOT BETWEEN 0 AND 52) UNION ALL
    -- Logical consistency between tenure fields
    SELECT 'DQ19','silver','YearsInCurrentRole <= YearsAtCompany','consistency',
           (SELECT COUNT(*) FROM silver.employee WHERE years_in_current_role > years_at_company) UNION ALL
    SELECT 'DQ20','silver','YearsSinceLastPromotion <= YearsAtCompany','consistency',
           (SELECT COUNT(*) FROM silver.employee WHERE years_since_last_promotion > years_at_company) UNION ALL
    SELECT 'DQ21','silver','YearsWithCurrManager <= YearsAtCompany','consistency',
           (SELECT COUNT(*) FROM silver.employee WHERE years_with_curr_manager > years_at_company) UNION ALL
    SELECT 'DQ22','silver','YearsAtCompany <= TotalWorkingYears','consistency',
           (SELECT COUNT(*) FROM silver.employee WHERE years_at_company > total_working_years) UNION ALL
    SELECT 'DQ23','silver','TotalWorkingYears <= Age - 14','consistency',
           (SELECT COUNT(*) FROM silver.employee WHERE total_working_years > age - 14) UNION ALL
    -- Referential integrity in Gold
    SELECT 'DQ24','gold','Every fact row has a valid employee/department/role/level/tenure/pattern key','referential_integrity',
           (SELECT COUNT(*) FROM gold.fact_workforce_snapshot f
              LEFT JOIN gold.dim_employee e USING (employee_key) LEFT JOIN gold.dim_department d USING (department_key)
              LEFT JOIN gold.dim_job_role r USING (job_role_key) LEFT JOIN gold.dim_job_level l USING (job_level_key)
              LEFT JOIN gold.dim_tenure_band t USING (tenure_band_key) LEFT JOIN gold.dim_work_pattern w USING (work_pattern_key)
            WHERE e.employee_key IS NULL OR d.department_key IS NULL OR r.job_role_key IS NULL OR l.job_level_key IS NULL
               OR t.tenure_band_key IS NULL OR w.work_pattern_key IS NULL) UNION ALL
    SELECT 'DQ25','gold','Every employee in exactly one tenure band','consistency',
           (SELECT COUNT(*) FROM (SELECT e.employee_number, COUNT(*) n FROM silver.employee e JOIN gold.dim_tenure_band tb
              ON e.years_at_company >= tb.min_years AND (tb.max_years IS NULL OR e.years_at_company <= tb.max_years)
              GROUP BY 1 HAVING n <> 1)) UNION ALL
    -- Metric reconciliation (attrition leavers identical in Silver and Gold)
    SELECT 'DQ26','gold','Leavers in Gold fact = leavers in Silver exit','reconciliation',
           ABS((SELECT SUM(attrition_flag) FROM gold.fact_workforce_snapshot) - (SELECT SUM(attrition_flag) FROM silver.exit)) UNION ALL
    SELECT 'DQ27','gold','Total monthly payroll Gold = Silver','reconciliation',
           ABS((SELECT SUM(monthly_income) FROM gold.fact_workforce_snapshot) - (SELECT SUM(monthly_income) FROM silver.payroll)) UNION ALL
    -- Informational profiling (not failures): constant columns
    SELECT 'DQ28','bronze','Constant columns detected (EmployeeCount, Over18, StandardHours) - informational','profiling',
           (SELECT (COUNT(DISTINCT EmployeeCount) = 1)::INT + (COUNT(DISTINCT Over18) = 1)::INT + (COUNT(DISTINCT StandardHours) = 1)::INT FROM bronze.hrms)
)
SELECT id AS check_id, layer, check_name, check_type, failed::INTEGER AS failed_records,
       CASE WHEN check_type = 'profiling' THEN 'INFO' WHEN failed = 0 THEN 'PASS' ELSE 'FAIL' END AS status
FROM checks
ORDER BY check_id;

SELECT * FROM gold.dq_results;
