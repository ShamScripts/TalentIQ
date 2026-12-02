# %% [markdown]
# # TalentIQ Fabric | nb03 Gold star schema
# Port of `04_SQL_Analytics/03_load_gold.sql`. Grain: one row per employee. Table names use the gold_ prefix in the Lakehouse.

# %%
# %run _common

# %%
for t in ["silver_employee", "silver_payroll", "silver_performance", "silver_training", "silver_exit"]:
    load(t)
save(spark.sql("SELECT CAST(ROW_NUMBER() OVER (ORDER BY department) AS INT) department_key, department department_name FROM (SELECT DISTINCT department FROM silver_employee)"), "gold_dim_department")
save(spark.sql("SELECT CAST(ROW_NUMBER() OVER (ORDER BY job_role) AS INT) job_role_key, job_role job_role_name FROM (SELECT DISTINCT job_role FROM silver_employee)"), "gold_dim_job_role")
save(spark.sql("""SELECT job_level job_level_key, job_level, CASE WHEN job_level = 1 THEN 'Entry' WHEN job_level IN (2, 3) THEN 'Intermediate' ELSE 'Senior' END level_band
FROM (SELECT DISTINCT job_level FROM silver_employee)"""), "gold_dim_job_level")
save(spark.createDataFrame([(1, "0-1 yrs", 0, 1), (2, "2-4 yrs", 2, 4), (3, "5-9 yrs", 5, 9), (4, "10-19 yrs", 10, 19), (5, "20+ yrs", 20, None)],
                           "tenure_band_key INT, tenure_band STRING, min_years INT, max_years INT"), "gold_dim_tenure_band")
save(spark.sql("""SELECT CAST(ROW_NUMBER() OVER (ORDER BY overtime, business_travel) AS INT) work_pattern_key, overtime, business_travel
FROM (SELECT DISTINCT overtime, business_travel FROM silver_employee)"""), "gold_dim_work_pattern")
save(spark.sql("""SELECT CAST(ROW_NUMBER() OVER (ORDER BY employee_number) AS INT) employee_key, employee_number, gender, marital_status, age,
  CASE WHEN age < 25 THEN '18-24' WHEN age < 35 THEN '25-34' WHEN age < 45 THEN '35-44' WHEN age < 55 THEN '45-54' ELSE '55+' END age_band,
  education_level, education_label, education_field, distance_from_home, num_companies_worked, total_working_years FROM silver_employee"""), "gold_dim_employee")
save(spark.sql("""
SELECT de.employee_key, dd.department_key, dr.job_role_key, dl.job_level_key, tb.tenure_band_key, wp.work_pattern_key, 1 headcount, x.attrition_flag,
  p.monthly_income,
  CAST(p.monthly_income / percentile(p.monthly_income, 0.5) OVER (PARTITION BY e.job_role, e.job_level) AS DOUBLE) internal_pay_ratio,
  p.percent_salary_hike, p.stock_option_level, e.years_at_company, e.years_in_current_role, e.years_since_last_promotion, e.years_with_curr_manager,
  pf.performance_rating, pf.job_involvement, pf.job_satisfaction, pf.environment_satisfaction, pf.relationship_satisfaction, pf.work_life_balance,
  CAST(pf.job_satisfaction + pf.environment_satisfaction + pf.relationship_satisfaction AS DOUBLE) / CAST(3 AS DOUBLE) satisfaction_index, t.training_times_last_year
FROM silver_employee e
JOIN silver_payroll p ON p.employee_number = e.employee_number JOIN silver_performance pf ON pf.employee_number = e.employee_number
JOIN silver_training t ON t.employee_number = e.employee_number JOIN silver_exit x ON x.employee_number = e.employee_number
JOIN gold_dim_employee de ON de.employee_number = e.employee_number JOIN gold_dim_department dd ON dd.department_name = e.department
JOIN gold_dim_job_role dr ON dr.job_role_name = e.job_role JOIN gold_dim_job_level dl ON dl.job_level = e.job_level
JOIN gold_dim_tenure_band tb ON e.years_at_company >= tb.min_years AND (tb.max_years IS NULL OR e.years_at_company <= tb.max_years)
JOIN gold_dim_work_pattern wp ON wp.overtime = e.overtime AND wp.business_travel = e.business_travel"""), "gold_fact_workforce_snapshot")

# %%
k = spark.sql("SELECT COUNT(*) n, SUM(attrition_flag) leavers, ROUND(AVG(attrition_flag) * 100, 2) rate, ROUND(AVG(satisfaction_index), 3) sat FROM gold_fact_workforce_snapshot").collect()[0]
print(k)
assert (k.n, k.leavers, float(k.rate)) == (1470, 237, 16.12)
