-- TalentIQ | 01_ddl.sql | DuckDB
-- Creates layer schemas and the Gold star schema. Grain and keys are declared before loading.
-- Gold grain: fact_workforce_snapshot = one row per employee in the single, undated IBM snapshot.
-- No date dimension is created: the source has no event or snapshot dates (fake dates are avoided).

CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;

DROP TABLE IF EXISTS gold.fact_retention_risk;
DROP TABLE IF EXISTS gold.fact_workforce_snapshot;
DROP TABLE IF EXISTS gold.dim_employee;
DROP TABLE IF EXISTS gold.dim_department;
DROP TABLE IF EXISTS gold.dim_job_role;
DROP TABLE IF EXISTS gold.dim_job_level;
DROP TABLE IF EXISTS gold.dim_tenure_band;
DROP TABLE IF EXISTS gold.dim_work_pattern;

CREATE TABLE gold.dim_department (
    department_key   INTEGER PRIMARY KEY,
    department_name  VARCHAR NOT NULL UNIQUE
);

CREATE TABLE gold.dim_job_role (
    job_role_key     INTEGER PRIMARY KEY,
    job_role_name    VARCHAR NOT NULL UNIQUE
);

CREATE TABLE gold.dim_job_level (
    job_level_key    INTEGER PRIMARY KEY,   -- equals source JobLevel 1..5
    job_level        INTEGER NOT NULL UNIQUE,
    level_band       VARCHAR NOT NULL       -- Entry / Intermediate / Senior
);

CREATE TABLE gold.dim_tenure_band (
    tenure_band_key  INTEGER PRIMARY KEY,
    tenure_band      VARCHAR NOT NULL UNIQUE,
    min_years        INTEGER NOT NULL,
    max_years        INTEGER                -- NULL = open-ended
);

CREATE TABLE gold.dim_work_pattern (       -- junk dimension
    work_pattern_key INTEGER PRIMARY KEY,
    overtime         VARCHAR NOT NULL,
    business_travel  VARCHAR NOT NULL,
    UNIQUE (overtime, business_travel)
);

CREATE TABLE gold.dim_employee (
    employee_key         INTEGER PRIMARY KEY,
    employee_number      INTEGER NOT NULL UNIQUE,   -- source business key
    gender               VARCHAR NOT NULL,
    marital_status       VARCHAR NOT NULL,
    age                  INTEGER NOT NULL,
    age_band             VARCHAR NOT NULL,
    education_level      INTEGER NOT NULL,
    education_label      VARCHAR NOT NULL,
    education_field      VARCHAR NOT NULL,
    distance_from_home   INTEGER NOT NULL,
    num_companies_worked INTEGER NOT NULL,
    total_working_years  INTEGER NOT NULL
);

CREATE TABLE gold.fact_workforce_snapshot (
    employee_key               INTEGER PRIMARY KEY REFERENCES gold.dim_employee(employee_key),
    department_key             INTEGER NOT NULL REFERENCES gold.dim_department(department_key),
    job_role_key               INTEGER NOT NULL REFERENCES gold.dim_job_role(job_role_key),
    job_level_key              INTEGER NOT NULL REFERENCES gold.dim_job_level(job_level_key),
    tenure_band_key            INTEGER NOT NULL REFERENCES gold.dim_tenure_band(tenure_band_key),
    work_pattern_key           INTEGER NOT NULL REFERENCES gold.dim_work_pattern(work_pattern_key),
    headcount                  INTEGER NOT NULL,       -- always 1, additive
    attrition_flag             INTEGER NOT NULL,       -- 1 = left (source Attrition = 'Yes')
    monthly_income             INTEGER NOT NULL,
    internal_pay_ratio         DOUBLE  NOT NULL,       -- income / median income of same role+level (internal, NOT market)
    percent_salary_hike        INTEGER NOT NULL,
    stock_option_level         INTEGER NOT NULL,
    years_at_company           INTEGER NOT NULL,
    years_in_current_role      INTEGER NOT NULL,
    years_since_last_promotion INTEGER NOT NULL,
    years_with_curr_manager    INTEGER NOT NULL,
    performance_rating         INTEGER NOT NULL,
    job_involvement            INTEGER NOT NULL,
    job_satisfaction           INTEGER NOT NULL,
    environment_satisfaction   INTEGER NOT NULL,
    relationship_satisfaction  INTEGER NOT NULL,
    work_life_balance          INTEGER NOT NULL,
    satisfaction_index         DOUBLE  NOT NULL,       -- mean of job, environment, relationship satisfaction (1-4)
    training_times_last_year   INTEGER NOT NULL
);

-- Populated by the ML step (06_Machine_Learning) through 05_load_risk.sql
CREATE TABLE gold.fact_retention_risk (
    employee_key        INTEGER PRIMARY KEY REFERENCES gold.dim_employee(employee_key),
    department_key      INTEGER NOT NULL REFERENCES gold.dim_department(department_key),
    job_role_key        INTEGER NOT NULL REFERENCES gold.dim_job_role(job_role_key),
    job_level_key       INTEGER NOT NULL REFERENCES gold.dim_job_level(job_level_key),
    tenure_band_key     INTEGER NOT NULL REFERENCES gold.dim_tenure_band(tenure_band_key),
    work_pattern_key    INTEGER NOT NULL REFERENCES gold.dim_work_pattern(work_pattern_key),
    attrition_flag      INTEGER NOT NULL,   -- observed outcome, for back-testing bands only
    risk_probability    DOUBLE  NOT NULL,   -- out-of-fold predicted probability (never scored by a model that saw the row)
    risk_band           VARCHAR NOT NULL,   -- Low / Medium / High
    risk_band_order     INTEGER NOT NULL,
    model_version       VARCHAR NOT NULL,
    score_type          VARCHAR NOT NULL    -- 'retrospective out-of-fold classification'
);
