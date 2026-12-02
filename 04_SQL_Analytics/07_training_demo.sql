-- TalentIQ | 07_training_demo.sql | DuckDB
-- SYNTHETIC training-effectiveness demonstration. Kept in its own schema (demo) so it can never be mistaken for
-- observed IBM data. Every row has is_synthetic = TRUE. Not used by the attrition model.
-- Effectiveness is measured at Kirkpatrick Level 2 (learning): pre/post assessment gain and pass rate (pass mark 70).
-- Programme rating rule (demo policy, stated up front): Effective = mean gain >= 10 points AND pass rate >= 50%;
-- Moderate = mean gain >= 6; otherwise Review.

CREATE SCHEMA IF NOT EXISTS demo;
CREATE OR REPLACE TABLE demo.dim_training_programme AS
SELECT ROW_NUMBER() OVER (ORDER BY programme_id) AS programme_key, programme_id, programme_name, scope,
       delivery_mode, duration_hours, is_synthetic, record_source, generator_version
FROM read_parquet('data/demo/demo_training_programme.parquet');

CREATE OR REPLACE TABLE demo.fact_training_enrolment AS
SELECT t.enrolment_id, e.employee_key, f.department_key, p.programme_key, t.cohort_seq, t.completion_status,
       CASE WHEN t.completion_status = 'Completed' THEN 1 ELSE 0 END AS completed_flag,
       t.pre_score, t.post_score, t.learning_gain,
       CASE WHEN t.passed IS NULL THEN NULL WHEN t.passed THEN 1 ELSE 0 END AS passed_flag,
       t.is_synthetic, t.record_source, t.generator_version, t.generator_seed
FROM read_parquet('data/demo/demo_training_enrolment.parquet') t
JOIN gold.dim_employee e ON e.employee_number = t.employee_number
JOIN gold.fact_workforce_snapshot f ON f.employee_key = e.employee_key
JOIN demo.dim_training_programme p ON p.programme_id = t.programme_id;

-- name: q17_training_demo_dq
SELECT 'TD01' AS check_id, 'Every enrolment links to a real IBM employee and programme' AS check_name,
       (SELECT COUNT(*) FROM read_parquet('data/demo/demo_training_enrolment.parquet')) - (SELECT COUNT(*) FROM demo.fact_training_enrolment) AS failed_records
UNION ALL SELECT 'TD02', 'Enrolments per employee = IBM TrainingTimesLastYear',
       (SELECT COUNT(*) FROM gold.fact_workforce_snapshot f LEFT JOIN
          (SELECT employee_key, COUNT(*) n FROM demo.fact_training_enrolment GROUP BY 1) d USING (employee_key)
        WHERE COALESCE(d.n, 0) <> f.training_times_last_year)
UNION ALL SELECT 'TD03', 'Scores within 0-100', (SELECT COUNT(*) FROM demo.fact_training_enrolment WHERE pre_score NOT BETWEEN 0 AND 100 OR post_score NOT BETWEEN 0 AND 100)
UNION ALL SELECT 'TD04', 'Post score present if and only if completed',
       (SELECT COUNT(*) FROM demo.fact_training_enrolment WHERE (completed_flag = 1) <> (post_score IS NOT NULL))
UNION ALL SELECT 'TD05', 'All rows flagged synthetic', (SELECT COUNT(*) FROM demo.fact_training_enrolment WHERE NOT is_synthetic OR record_source <> 'SYNTHETIC_DEMO')
UNION ALL SELECT 'TD06', 'Enrolment IDs unique', (SELECT COUNT(*) - COUNT(DISTINCT enrolment_id) FROM demo.fact_training_enrolment)
UNION ALL SELECT 'TD07', 'Programme eligibility respected (dept-specific programmes only in that department)',
       (SELECT COUNT(*) FROM demo.fact_training_enrolment t JOIN demo.dim_training_programme p USING (programme_key)
        JOIN gold.dim_department d ON d.department_key = t.department_key WHERE p.scope <> 'All' AND p.scope <> d.department_name);

-- name: q18_training_demo_kpis
SELECT 'SYNTHETIC DEMO' AS data_label, COUNT(*) AS enrolments, COUNT(DISTINCT employee_key) AS learners,
       ROUND(AVG(completed_flag) * 100, 2) AS completion_rate_pct,
       ROUND(AVG(passed_flag) * 100, 2) AS pass_rate_pct_of_completers,
       ROUND(AVG(pre_score), 2) AS avg_pre_score, ROUND(AVG(post_score), 2) AS avg_post_score,
       ROUND(AVG(learning_gain), 2) AS avg_learning_gain
FROM demo.fact_training_enrolment;

-- name: q19_training_demo_by_programme
SELECT 'SYNTHETIC DEMO' AS data_label, p.programme_id, p.programme_name, p.scope, COUNT(*) AS enrolments,
       ROUND(AVG(t.completed_flag) * 100, 1) AS completion_rate_pct,
       ROUND(AVG(t.passed_flag) * 100, 1) AS pass_rate_pct,
       ROUND(AVG(t.learning_gain), 2) AS avg_learning_gain,
       ROUND(AVG(t.learning_gain) / NULLIF(STDDEV_SAMP(t.pre_score), 0), 2) AS standardised_gain,
       CASE WHEN AVG(t.learning_gain) >= 10 AND AVG(t.passed_flag) >= 0.5 THEN 'Effective'
            WHEN AVG(t.learning_gain) >= 6 THEN 'Moderate' ELSE 'Review' END AS effectiveness_rating
FROM demo.fact_training_enrolment t JOIN demo.dim_training_programme p USING (programme_key)
GROUP BY ALL ORDER BY avg_learning_gain DESC;

-- name: q20_training_demo_by_department
SELECT 'SYNTHETIC DEMO' AS data_label, d.department_name, COUNT(*) AS enrolments,
       ROUND(AVG(t.completed_flag) * 100, 1) AS completion_rate_pct, ROUND(AVG(t.passed_flag) * 100, 1) AS pass_rate_pct,
       ROUND(AVG(t.learning_gain), 2) AS avg_learning_gain
FROM demo.fact_training_enrolment t JOIN gold.dim_department d ON d.department_key = t.department_key
GROUP BY ALL ORDER BY 1, 2;
