-- TalentIQ | 03_load_gold.sql | DuckDB
-- Loads conformed dimensions and the workforce snapshot fact from Silver.

INSERT INTO gold.dim_department
SELECT ROW_NUMBER() OVER (ORDER BY department) AS department_key, department
FROM (SELECT DISTINCT department FROM silver.employee);

INSERT INTO gold.dim_job_role
SELECT ROW_NUMBER() OVER (ORDER BY job_role) AS job_role_key, job_role
FROM (SELECT DISTINCT job_role FROM silver.employee);

INSERT INTO gold.dim_job_level
SELECT job_level, job_level,
       CASE WHEN job_level = 1 THEN 'Entry' WHEN job_level IN (2, 3) THEN 'Intermediate' ELSE 'Senior' END
FROM (SELECT DISTINCT job_level FROM silver.employee);

INSERT INTO gold.dim_tenure_band VALUES
    (1, '0-1 yrs', 0, 1),
    (2, '2-4 yrs', 2, 4),
    (3, '5-9 yrs', 5, 9),
    (4, '10-19 yrs', 10, 19),
    (5, '20+ yrs', 20, NULL);

INSERT INTO gold.dim_work_pattern
SELECT ROW_NUMBER() OVER (ORDER BY overtime, business_travel), overtime, business_travel
FROM (SELECT DISTINCT overtime, business_travel FROM silver.employee);

INSERT INTO gold.dim_employee
SELECT
    ROW_NUMBER() OVER (ORDER BY employee_number) AS employee_key,
    employee_number, gender, marital_status, age,
    CASE WHEN age < 25 THEN '18-24' WHEN age < 35 THEN '25-34' WHEN age < 45 THEN '35-44'
         WHEN age < 55 THEN '45-54' ELSE '55+' END AS age_band,
    education_level, education_label, education_field, distance_from_home,
    num_companies_worked, total_working_years
FROM silver.employee;

INSERT INTO gold.fact_workforce_snapshot
SELECT
    de.employee_key,
    dd.department_key,
    dr.job_role_key,
    dl.job_level_key,
    tb.tenure_band_key,
    wp.work_pattern_key,
    1                                   AS headcount,
    x.attrition_flag,
    p.monthly_income,
    p.monthly_income / MEDIAN(p.monthly_income) OVER (PARTITION BY e.job_role, e.job_level) AS internal_pay_ratio,
    p.percent_salary_hike,
    p.stock_option_level,
    e.years_at_company,
    e.years_in_current_role,
    e.years_since_last_promotion,
    e.years_with_curr_manager,
    pf.performance_rating,
    pf.job_involvement,
    pf.job_satisfaction,
    pf.environment_satisfaction,
    pf.relationship_satisfaction,
    pf.work_life_balance,
    (pf.job_satisfaction + pf.environment_satisfaction + pf.relationship_satisfaction) / 3.0 AS satisfaction_index,
    t.training_times_last_year
FROM silver.employee e
JOIN silver.payroll     p  USING (employee_number)
JOIN silver.performance pf USING (employee_number)
JOIN silver.training    t  USING (employee_number)
JOIN silver.exit        x  USING (employee_number)
JOIN gold.dim_employee   de ON de.employee_number = e.employee_number
JOIN gold.dim_department dd ON dd.department_name = e.department
JOIN gold.dim_job_role   dr ON dr.job_role_name   = e.job_role
JOIN gold.dim_job_level  dl ON dl.job_level       = e.job_level
JOIN gold.dim_tenure_band tb ON e.years_at_company >= tb.min_years
                            AND (tb.max_years IS NULL OR e.years_at_company <= tb.max_years)
JOIN gold.dim_work_pattern wp ON wp.overtime = e.overtime AND wp.business_travel = e.business_travel;
