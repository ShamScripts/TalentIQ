-- TalentIQ | 06_load_risk.sql | DuckDB
-- Loads out-of-fold retention risk scores produced by notebook 03 into Gold, validates, and summarises.
DELETE FROM gold.fact_retention_risk;
INSERT INTO gold.fact_retention_risk
SELECT e.employee_key, f.department_key, f.job_role_key, f.job_level_key, f.tenure_band_key, f.work_pattern_key,
       f.attrition_flag, r.risk_probability, r.risk_band, r.risk_band_order, r.model_version, r.score_type
FROM read_csv_auto('06_Machine_Learning/artifacts/retention_risk_scores_oof.csv') r
JOIN gold.dim_employee e ON e.employee_number = r.employee_number
JOIN gold.fact_workforce_snapshot f ON f.employee_key = e.employee_key;

-- name: q14_risk_validation
SELECT (SELECT COUNT(*) FROM gold.fact_retention_risk) AS scored_rows,
       (SELECT COUNT(*) FROM gold.fact_workforce_snapshot) AS fact_rows,
       (SELECT COUNT(*) FROM gold.fact_retention_risk WHERE risk_probability NOT BETWEEN 0 AND 1) AS out_of_range,
       (SELECT COUNT(*) FROM gold.fact_workforce_snapshot f LEFT JOIN gold.fact_retention_risk r USING (employee_key)
         WHERE r.employee_key IS NULL) AS unscored_employees;

-- name: q15_risk_band_summary
SELECT r.risk_band, COUNT(*) AS employees, SUM(r.attrition_flag)::INTEGER AS observed_leavers,
       ROUND(AVG(r.attrition_flag) * 100, 2) AS observed_attrition_pct, ROUND(AVG(r.risk_probability) * 100, 2) AS mean_risk_pct
FROM gold.fact_retention_risk r
GROUP BY r.risk_band, r.risk_band_order ORDER BY r.risk_band_order;

-- name: q16_high_risk_by_department_role
-- Aggregate view only; individual scores must not drive adverse decisions.
SELECT d.department_name, ro.job_role_name, COUNT(*) AS headcount,
       SUM(CASE WHEN r.risk_band = 'High' THEN 1 ELSE 0 END)::INTEGER AS high_risk,
       ROUND(AVG(CASE WHEN r.risk_band = 'High' THEN 1.0 ELSE 0 END) * 100, 2) AS high_risk_pct,
       ROUND(AVG(r.risk_probability) * 100, 2) AS mean_risk_pct
FROM gold.fact_retention_risk r
JOIN gold.dim_department d ON d.department_key = r.department_key JOIN gold.dim_job_role ro ON ro.job_role_key = r.job_role_key
GROUP BY 1, 2 ORDER BY mean_risk_pct DESC;
