-- TalentIQ | 02_load_bronze_silver.sql | DuckDB
-- Bronze: immutable copies of the landed parquet extracts (with ingestion metadata).
-- Silver: typed, standardised, decoded records; one row per employee per extract.

CREATE OR REPLACE TABLE bronze.hrms                AS SELECT * FROM read_parquet('data/bronze/hrms.parquet');
CREATE OR REPLACE TABLE bronze.payroll             AS SELECT * FROM read_parquet('data/bronze/payroll.parquet');
CREATE OR REPLACE TABLE bronze.performance_reviews AS SELECT * FROM read_parquet('data/bronze/performance_reviews.parquet');
CREATE OR REPLACE TABLE bronze.engagement_survey   AS SELECT * FROM read_parquet('data/bronze/engagement_survey.parquet');
CREATE OR REPLACE TABLE bronze.training_records    AS SELECT * FROM read_parquet('data/bronze/training_records.parquet');
CREATE OR REPLACE TABLE bronze.exit_data           AS SELECT * FROM read_parquet('data/bronze/exit_data.parquet');

-- ---------- Silver ----------
-- Constant columns (EmployeeCount=1, Over18='Y', StandardHours=80) are retained in Bronze and
-- dropped from Silver because they carry no information (documented in the DQ report).
CREATE OR REPLACE TABLE silver.employee AS
SELECT
    CAST(EmployeeNumber AS INTEGER)                    AS employee_number,
    CAST(Age AS INTEGER)                               AS age,
    TRIM(Gender)                                       AS gender,
    TRIM(MaritalStatus)                                AS marital_status,
    CAST(Education AS INTEGER)                         AS education_level,
    CASE Education WHEN 1 THEN 'Below College' WHEN 2 THEN 'College' WHEN 3 THEN 'Bachelor'
                   WHEN 4 THEN 'Master' WHEN 5 THEN 'Doctor' END AS education_label,
    TRIM(EducationField)                               AS education_field,
    TRIM(Department)                                   AS department,
    TRIM(JobRole)                                      AS job_role,
    CAST(JobLevel AS INTEGER)                          AS job_level,
    CASE TRIM(BusinessTravel) WHEN 'Non-Travel' THEN 'Non-Travel'
                              WHEN 'Travel_Rarely' THEN 'Travel Rarely'
                              WHEN 'Travel_Frequently' THEN 'Travel Frequently' END AS business_travel,
    CAST(DistanceFromHome AS INTEGER)                  AS distance_from_home,
    TRIM(OverTime)                                     AS overtime,
    CAST(NumCompaniesWorked AS INTEGER)                AS num_companies_worked,
    CAST(TotalWorkingYears AS INTEGER)                 AS total_working_years,
    CAST(YearsAtCompany AS INTEGER)                    AS years_at_company,
    CAST(YearsInCurrentRole AS INTEGER)                AS years_in_current_role,
    CAST(YearsSinceLastPromotion AS INTEGER)           AS years_since_last_promotion,
    CAST(YearsWithCurrManager AS INTEGER)              AS years_with_curr_manager,
    _batch_id
FROM bronze.hrms;

-- DailyRate, HourlyRate, MonthlyRate are undocumented in the source and do not reconcile with
-- MonthlyIncome; they are kept in Silver for transparency but excluded from Gold and the model.
CREATE OR REPLACE TABLE silver.payroll AS
SELECT
    CAST(EmployeeNumber AS INTEGER)    AS employee_number,
    CAST(MonthlyIncome AS INTEGER)     AS monthly_income,
    CAST(PercentSalaryHike AS INTEGER) AS percent_salary_hike,
    CAST(StockOptionLevel AS INTEGER)  AS stock_option_level,
    CAST(DailyRate AS INTEGER)         AS daily_rate_undocumented,
    CAST(HourlyRate AS INTEGER)        AS hourly_rate_undocumented,
    CAST(MonthlyRate AS INTEGER)       AS monthly_rate_undocumented,
    _batch_id
FROM bronze.payroll;

CREATE OR REPLACE TABLE silver.performance AS
SELECT
    CAST(p.EmployeeNumber AS INTEGER)            AS employee_number,
    CAST(p.PerformanceRating AS INTEGER)         AS performance_rating,
    CASE p.PerformanceRating WHEN 1 THEN 'Low' WHEN 2 THEN 'Good' WHEN 3 THEN 'Excellent'
                             WHEN 4 THEN 'Outstanding' END AS performance_label,
    CAST(p.JobInvolvement AS INTEGER)            AS job_involvement,
    CAST(s.JobSatisfaction AS INTEGER)           AS job_satisfaction,
    CAST(s.EnvironmentSatisfaction AS INTEGER)   AS environment_satisfaction,
    CAST(s.RelationshipSatisfaction AS INTEGER)  AS relationship_satisfaction,
    CAST(s.WorkLifeBalance AS INTEGER)           AS work_life_balance,
    p._batch_id
FROM bronze.performance_reviews p
JOIN bronze.engagement_survey s USING (EmployeeNumber);

CREATE OR REPLACE TABLE silver.training AS
SELECT CAST(EmployeeNumber AS INTEGER) AS employee_number,
       CAST(TrainingTimesLastYear AS INTEGER) AS training_times_last_year,
       _batch_id
FROM bronze.training_records;

CREATE OR REPLACE TABLE silver.exit AS
SELECT CAST(EmployeeNumber AS INTEGER) AS employee_number,
       CASE TRIM(Attrition) WHEN 'Yes' THEN 1 WHEN 'No' THEN 0 END AS attrition_flag,
       _batch_id
FROM bronze.exit_data;
