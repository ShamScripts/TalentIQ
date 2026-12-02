# %% [markdown]
# # TalentIQ Fabric | nb02 Silver
# Typed, decoded records (port of `04_SQL_Analytics/02_load_bronze_silver.sql`) plus core data-quality assertions.

# %%
# %run _common

# %%
for t in ["bronze_hrms", "bronze_payroll", "bronze_performance_reviews", "bronze_engagement_survey", "bronze_training_records", "bronze_exit_data"]:
    load(t)
save(spark.sql("""
SELECT CAST(EmployeeNumber AS INT) employee_number, CAST(Age AS INT) age, TRIM(Gender) gender, TRIM(MaritalStatus) marital_status,
       CAST(Education AS INT) education_level,
       CASE Education WHEN 1 THEN 'Below College' WHEN 2 THEN 'College' WHEN 3 THEN 'Bachelor' WHEN 4 THEN 'Master' WHEN 5 THEN 'Doctor' END education_label,
       TRIM(EducationField) education_field, TRIM(Department) department, TRIM(JobRole) job_role, CAST(JobLevel AS INT) job_level,
       CASE TRIM(BusinessTravel) WHEN 'Non-Travel' THEN 'Non-Travel' WHEN 'Travel_Rarely' THEN 'Travel Rarely' WHEN 'Travel_Frequently' THEN 'Travel Frequently' END business_travel,
       CAST(DistanceFromHome AS INT) distance_from_home, TRIM(OverTime) overtime, CAST(NumCompaniesWorked AS INT) num_companies_worked,
       CAST(TotalWorkingYears AS INT) total_working_years, CAST(YearsAtCompany AS INT) years_at_company, CAST(YearsInCurrentRole AS INT) years_in_current_role,
       CAST(YearsSinceLastPromotion AS INT) years_since_last_promotion, CAST(YearsWithCurrManager AS INT) years_with_curr_manager
FROM bronze_hrms"""), "silver_employee")
save(spark.sql("""SELECT CAST(EmployeeNumber AS INT) employee_number, CAST(MonthlyIncome AS INT) monthly_income, CAST(PercentSalaryHike AS INT) percent_salary_hike,
       CAST(StockOptionLevel AS INT) stock_option_level FROM bronze_payroll"""), "silver_payroll")
save(spark.sql("""SELECT CAST(p.EmployeeNumber AS INT) employee_number, CAST(p.PerformanceRating AS INT) performance_rating, CAST(p.JobInvolvement AS INT) job_involvement,
       CAST(s.JobSatisfaction AS INT) job_satisfaction, CAST(s.EnvironmentSatisfaction AS INT) environment_satisfaction,
       CAST(s.RelationshipSatisfaction AS INT) relationship_satisfaction, CAST(s.WorkLifeBalance AS INT) work_life_balance
FROM bronze_performance_reviews p JOIN bronze_engagement_survey s ON p.EmployeeNumber = s.EmployeeNumber"""), "silver_performance")
save(spark.sql("SELECT CAST(EmployeeNumber AS INT) employee_number, CAST(TrainingTimesLastYear AS INT) training_times_last_year FROM bronze_training_records"), "silver_training")
save(spark.sql("SELECT CAST(EmployeeNumber AS INT) employee_number, CASE TRIM(CAST(Attrition AS STRING)) WHEN 'Yes' THEN 1 WHEN 'No' THEN 0 END attrition_flag FROM bronze_exit_data"), "silver_exit")

# %%
dq = spark.sql("""
SELECT 'rows=1470' c, (SELECT COUNT(*) FROM silver_employee) = 1470 ok UNION ALL
SELECT 'unique employee', (SELECT COUNT(*) - COUNT(DISTINCT employee_number) FROM silver_employee) = 0 UNION ALL
SELECT 'decoded labels non-null', (SELECT COUNT(*) FROM silver_employee WHERE education_label IS NULL OR business_travel IS NULL) = 0 UNION ALL
SELECT 'attrition decoded', (SELECT COUNT(*) FROM silver_exit WHERE attrition_flag IS NULL) = 0 UNION ALL
SELECT 'role tenure <= company tenure', (SELECT COUNT(*) FROM silver_employee WHERE years_in_current_role > years_at_company) = 0
""").collect()
for r in dq: print(r.c, "PASS" if r.ok else "FAIL")
assert all(r.ok for r in dq)
