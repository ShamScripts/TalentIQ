-- TalentIQ | 05_analytics.sql | DuckDB
-- Business questions for the CHRO. Each block starts with "-- name:" and its result is saved to
-- 04_SQL_Analytics/output/<name>.csv by the pipeline runner.
-- Metric definitions (identical in SQL, Python and DAX):
--   Attrition rate (snapshot) = leavers / headcount in the snapshot. NOT an annual turnover rate.
--   Satisfaction index        = mean(job, environment, relationship satisfaction), scale 1-4.
--   Internal pay ratio        = monthly income / median income of same job role and job level.

-- name: q01_headline_kpis
SELECT COUNT(*)                                        AS headcount,
       SUM(attrition_flag)::INTEGER                    AS leavers,
       ROUND(AVG(attrition_flag) * 100, 2)             AS attrition_rate_pct,
       ROUND(AVG(satisfaction_index), 3)               AS avg_satisfaction_index,
       ROUND(AVG(CASE WHEN job_satisfaction >= 3 THEN 1.0 ELSE 0 END) * 100, 2) AS pct_job_satisfied,
       ROUND(AVG(training_times_last_year), 3)         AS avg_trainings_last_year,
       ROUND(AVG(monthly_income), 2)                   AS avg_monthly_income,
       ROUND(AVG(years_at_company), 2)                 AS avg_tenure_years
FROM gold.fact_workforce_snapshot;

-- name: q02_attrition_by_department
SELECT d.department_name, COUNT(*) AS headcount, SUM(attrition_flag)::INTEGER AS leavers,
       ROUND(AVG(attrition_flag) * 100, 2) AS attrition_rate_pct
FROM gold.fact_workforce_snapshot f JOIN gold.dim_department d USING (department_key)
GROUP BY 1 ORDER BY attrition_rate_pct DESC;

-- name: q03_attrition_by_job_role
SELECT r.job_role_name, COUNT(*) AS headcount, SUM(attrition_flag)::INTEGER AS leavers,
       ROUND(AVG(attrition_flag) * 100, 2) AS attrition_rate_pct,
       ROUND(AVG(monthly_income), 0) AS avg_monthly_income
FROM gold.fact_workforce_snapshot f JOIN gold.dim_job_role r USING (job_role_key)
GROUP BY 1 ORDER BY attrition_rate_pct DESC;

-- name: q04_attrition_by_tenure_band
SELECT t.tenure_band, COUNT(*) AS headcount, SUM(attrition_flag)::INTEGER AS leavers,
       ROUND(AVG(attrition_flag) * 100, 2) AS attrition_rate_pct
FROM gold.fact_workforce_snapshot f JOIN gold.dim_tenure_band t USING (tenure_band_key)
GROUP BY t.tenure_band_key, 1 ORDER BY t.tenure_band_key;

-- name: q05_attrition_by_overtime_travel
SELECT w.overtime, w.business_travel, COUNT(*) AS headcount, SUM(attrition_flag)::INTEGER AS leavers,
       ROUND(AVG(attrition_flag) * 100, 2) AS attrition_rate_pct
FROM gold.fact_workforce_snapshot f JOIN gold.dim_work_pattern w USING (work_pattern_key)
GROUP BY 1, 2 ORDER BY 1 DESC, attrition_rate_pct DESC;

-- name: q06_attrition_by_job_level_pay
SELECT l.job_level, l.level_band, COUNT(*) AS headcount,
       ROUND(AVG(attrition_flag) * 100, 2) AS attrition_rate_pct,
       ROUND(MEDIAN(monthly_income), 0) AS median_monthly_income
FROM gold.fact_workforce_snapshot f JOIN gold.dim_job_level l USING (job_level_key)
GROUP BY 1, 2 ORDER BY 1;

-- name: q07_internal_pay_position
-- Internal equity only: the dataset has no external market benchmark, so this is NOT salary competitiveness.
SELECT CASE WHEN internal_pay_ratio < 0.85 THEN '1. Below 0.85 of role-level median'
            WHEN internal_pay_ratio <= 1.15 THEN '2. 0.85-1.15 (around median)'
            ELSE '3. Above 1.15 of role-level median' END AS internal_pay_position,
       COUNT(*) AS headcount, ROUND(AVG(attrition_flag) * 100, 2) AS attrition_rate_pct
FROM gold.fact_workforce_snapshot GROUP BY 1 ORDER BY 1;

-- name: q08_promotion_stagnation
SELECT CASE WHEN years_since_last_promotion = 0 THEN '0 (promoted this year)'
            WHEN years_since_last_promotion <= 2 THEN '1-2'
            WHEN years_since_last_promotion <= 5 THEN '3-5'
            ELSE '6+' END AS years_since_promotion,
       COUNT(*) AS headcount, ROUND(AVG(attrition_flag) * 100, 2) AS attrition_rate_pct
FROM gold.fact_workforce_snapshot GROUP BY 1 ORDER BY 1;

-- name: q09_satisfaction_vs_attrition
SELECT job_satisfaction, environment_satisfaction >= 3 AS env_satisfied, COUNT(*) AS headcount,
       ROUND(AVG(attrition_flag) * 100, 2) AS attrition_rate_pct
FROM gold.fact_workforce_snapshot GROUP BY 1, 2 ORDER BY 1, 2;

-- name: q10_work_life_balance
SELECT work_life_balance, COUNT(*) AS headcount, ROUND(AVG(attrition_flag) * 100, 2) AS attrition_rate_pct
FROM gold.fact_workforce_snapshot GROUP BY 1 ORDER BY 1;

-- name: q11_learning_participation
-- Participation only. Training effectiveness cannot be measured: no training outcome data exists.
SELECT training_times_last_year, COUNT(*) AS headcount,
       ROUND(AVG(attrition_flag) * 100, 2) AS attrition_rate_pct,
       ROUND(AVG(performance_rating), 3) AS avg_performance_rating
FROM gold.fact_workforce_snapshot GROUP BY 1 ORDER BY 1;

-- name: q12_department_scorecard
SELECT d.department_name, COUNT(*) AS headcount,
       ROUND(AVG(attrition_flag) * 100, 2) AS attrition_rate_pct,
       ROUND(AVG(satisfaction_index), 3) AS avg_satisfaction_index,
       ROUND(AVG(CASE WHEN w.overtime = 'Yes' THEN 1.0 ELSE 0 END) * 100, 2) AS overtime_pct,
       ROUND(AVG(training_times_last_year), 2) AS avg_trainings,
       ROUND(AVG(years_since_last_promotion), 2) AS avg_years_since_promotion
FROM gold.fact_workforce_snapshot f
JOIN gold.dim_department d USING (department_key) JOIN gold.dim_work_pattern w USING (work_pattern_key)
GROUP BY 1 ORDER BY attrition_rate_pct DESC;

-- name: q13_early_tenure_overtime_segment
-- Highest-concern segment combining two strongest observed associations.
SELECT CASE WHEN years_at_company <= 2 THEN '0-2 yrs' ELSE '3+ yrs' END AS tenure_group,
       w.overtime, l.level_band, COUNT(*) AS headcount, SUM(attrition_flag)::INTEGER AS leavers,
       ROUND(AVG(attrition_flag) * 100, 2) AS attrition_rate_pct
FROM gold.fact_workforce_snapshot f
JOIN gold.dim_work_pattern w USING (work_pattern_key) JOIN gold.dim_job_level l USING (job_level_key)
GROUP BY 1, 2, 3 HAVING COUNT(*) >= 20 ORDER BY attrition_rate_pct DESC;
