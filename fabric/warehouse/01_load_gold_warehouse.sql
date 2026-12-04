-- TalentIQ | Fabric Warehouse load of the Gold star schema WITHOUT Spark (generated; do not edit by hand).
-- Run in a Fabric Warehouse (e.g. talentiq_wh) in workspace TalentIQ. Source: Parquet files uploaded to the
-- Lakehouse talentiq_lh under Files/gold/ (data/gold/*.parquet from the repo).
-- Replace <workspace> and <lakehouse> in the OneLake URLs below (e.g. TalentIQ and talentiq_lh.Lakehouse);
-- do not commit the filled-in version if it contains IDs. COPY INTO from OneLake is a Fabric preview feature.
-- Expected after load: fact_workforce_snapshot 1470 rows, 237 leavers, attrition 16.12%.

-- dim_department: 3 rows
DROP TABLE IF EXISTS dbo.dim_department;
CREATE TABLE dbo.dim_department (
    department_key INT,
    department_name VARCHAR(200)
);
COPY INTO dbo.dim_department
FROM 'https://onelake.dfs.fabric.microsoft.com/<workspace>/<lakehouse>/Files/gold/dim_department.parquet'
WITH (FILE_TYPE = 'PARQUET');

-- dim_job_role: 9 rows
DROP TABLE IF EXISTS dbo.dim_job_role;
CREATE TABLE dbo.dim_job_role (
    job_role_key INT,
    job_role_name VARCHAR(200)
);
COPY INTO dbo.dim_job_role
FROM 'https://onelake.dfs.fabric.microsoft.com/<workspace>/<lakehouse>/Files/gold/dim_job_role.parquet'
WITH (FILE_TYPE = 'PARQUET');

-- dim_job_level: 5 rows
DROP TABLE IF EXISTS dbo.dim_job_level;
CREATE TABLE dbo.dim_job_level (
    job_level_key INT,
    job_level INT,
    level_band VARCHAR(200)
);
COPY INTO dbo.dim_job_level
FROM 'https://onelake.dfs.fabric.microsoft.com/<workspace>/<lakehouse>/Files/gold/dim_job_level.parquet'
WITH (FILE_TYPE = 'PARQUET');

-- dim_tenure_band: 5 rows
DROP TABLE IF EXISTS dbo.dim_tenure_band;
CREATE TABLE dbo.dim_tenure_band (
    tenure_band_key INT,
    tenure_band VARCHAR(200),
    min_years INT,
    max_years INT
);
COPY INTO dbo.dim_tenure_band
FROM 'https://onelake.dfs.fabric.microsoft.com/<workspace>/<lakehouse>/Files/gold/dim_tenure_band.parquet'
WITH (FILE_TYPE = 'PARQUET');

-- dim_work_pattern: 6 rows
DROP TABLE IF EXISTS dbo.dim_work_pattern;
CREATE TABLE dbo.dim_work_pattern (
    work_pattern_key INT,
    overtime VARCHAR(200),
    business_travel VARCHAR(200)
);
COPY INTO dbo.dim_work_pattern
FROM 'https://onelake.dfs.fabric.microsoft.com/<workspace>/<lakehouse>/Files/gold/dim_work_pattern.parquet'
WITH (FILE_TYPE = 'PARQUET');

-- dim_employee: 1470 rows
DROP TABLE IF EXISTS dbo.dim_employee;
CREATE TABLE dbo.dim_employee (
    employee_key INT,
    employee_number INT,
    gender VARCHAR(200),
    marital_status VARCHAR(200),
    age INT,
    age_band VARCHAR(200),
    education_level INT,
    education_label VARCHAR(200),
    education_field VARCHAR(200),
    distance_from_home INT,
    num_companies_worked INT,
    total_working_years INT
);
COPY INTO dbo.dim_employee
FROM 'https://onelake.dfs.fabric.microsoft.com/<workspace>/<lakehouse>/Files/gold/dim_employee.parquet'
WITH (FILE_TYPE = 'PARQUET');

-- fact_workforce_snapshot: 1470 rows
DROP TABLE IF EXISTS dbo.fact_workforce_snapshot;
CREATE TABLE dbo.fact_workforce_snapshot (
    employee_key INT,
    department_key INT,
    job_role_key INT,
    job_level_key INT,
    tenure_band_key INT,
    work_pattern_key INT,
    headcount INT,
    attrition_flag INT,
    monthly_income INT,
    internal_pay_ratio FLOAT,
    percent_salary_hike INT,
    stock_option_level INT,
    years_at_company INT,
    years_in_current_role INT,
    years_since_last_promotion INT,
    years_with_curr_manager INT,
    performance_rating INT,
    job_involvement INT,
    job_satisfaction INT,
    environment_satisfaction INT,
    relationship_satisfaction INT,
    work_life_balance INT,
    satisfaction_index FLOAT,
    training_times_last_year INT
);
COPY INTO dbo.fact_workforce_snapshot
FROM 'https://onelake.dfs.fabric.microsoft.com/<workspace>/<lakehouse>/Files/gold/fact_workforce_snapshot.parquet'
WITH (FILE_TYPE = 'PARQUET');

-- fact_retention_risk: 1470 rows
DROP TABLE IF EXISTS dbo.fact_retention_risk;
CREATE TABLE dbo.fact_retention_risk (
    employee_key INT,
    department_key INT,
    job_role_key INT,
    job_level_key INT,
    tenure_band_key INT,
    work_pattern_key INT,
    attrition_flag INT,
    risk_probability FLOAT,
    risk_band VARCHAR(200),
    risk_band_order INT,
    model_version VARCHAR(200),
    score_type VARCHAR(200)
);
COPY INTO dbo.fact_retention_risk
FROM 'https://onelake.dfs.fabric.microsoft.com/<workspace>/<lakehouse>/Files/gold/fact_retention_risk.parquet'
WITH (FILE_TYPE = 'PARQUET');

-- Validation (compare with 04_SQL_Analytics/output/q01_headline_kpis.csv)
SELECT 'fact_workforce_snapshot' AS t, COUNT(*) AS n FROM dbo.fact_workforce_snapshot
UNION ALL SELECT 'dim_department', COUNT(*) FROM dbo.dim_department
UNION ALL SELECT 'dim_job_role', COUNT(*) FROM dbo.dim_job_role
UNION ALL SELECT 'dim_job_level', COUNT(*) FROM dbo.dim_job_level
UNION ALL SELECT 'dim_tenure_band', COUNT(*) FROM dbo.dim_tenure_band
UNION ALL SELECT 'dim_work_pattern', COUNT(*) FROM dbo.dim_work_pattern
UNION ALL SELECT 'dim_employee', COUNT(*) FROM dbo.dim_employee
UNION ALL SELECT 'fact_retention_risk', COUNT(*) FROM dbo.fact_retention_risk;
SELECT COUNT(*) AS headcount, SUM(attrition_flag) AS leavers,
       ROUND(AVG(CAST(attrition_flag AS FLOAT)) * 100, 2) AS attrition_rate_pct FROM dbo.fact_workforce_snapshot;
