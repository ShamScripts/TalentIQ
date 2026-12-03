-- TalentIQ | 08_benchmarks_uci.sql | DuckDB
-- External benchmark: UCI Absenteeism at Work (Martiniano & Ferreira 2012, CC BY 4.0, DOI 10.24432/C5X882).
-- 740 absence records, July 2007 to July 2010, one courier company in Brazil. Real, de-identified data.
-- Kept in its own schema (benchmark). NEVER joined to IBM employees and NEVER used as a model feature.
-- Health, lifestyle, family, education, pay-related and disciplinary fields were removed before this file was
-- committed (src/talentiq/benchmarks.py). Results describe one company and are context, not a norm.

CREATE SCHEMA IF NOT EXISTS benchmark;
CREATE OR REPLACE TABLE benchmark.uci_absence AS
SELECT * FROM read_csv('01_Raw_Datasets/uci_absenteeism/uci_absence_minimised.csv', header = true);

-- name: q18_uci_absence_by_month
SELECT month_of_absence, COUNT(*) AS absence_records, SUM(absence_hours) AS total_hours,
       ROUND(AVG(absence_hours), 2) AS avg_hours_per_record
FROM benchmark.uci_absence WHERE month_of_absence BETWEEN 1 AND 12
GROUP BY 1 ORDER BY 1;

-- name: q19_uci_absence_by_weekday
SELECT day_of_week_code, day_of_week, COUNT(*) AS absence_records, SUM(absence_hours) AS total_hours,
       ROUND(AVG(absence_hours), 2) AS avg_hours_per_record
FROM benchmark.uci_absence GROUP BY 1, 2 ORDER BY 1;

-- name: q20_uci_absence_by_service
SELECT CASE WHEN service_years < 5 THEN '0-4 yrs' WHEN service_years < 10 THEN '5-9 yrs'
            WHEN service_years < 15 THEN '10-14 yrs' ELSE '15+ yrs' END AS service_band,
       COUNT(DISTINCT worker_pseudonym) AS workers, COUNT(*) AS absence_records, SUM(absence_hours) AS total_hours,
       ROUND(SUM(absence_hours) / COUNT(DISTINCT worker_pseudonym), 1) AS hours_per_worker
FROM benchmark.uci_absence GROUP BY 1 ORDER BY MIN(service_years);

-- name: q21_uci_absence_duration_profile
SELECT CASE WHEN absence_hours = 0 THEN '0 h (recorded, no time lost)' WHEN absence_hours <= 4 THEN '1-4 h'
            WHEN absence_hours <= 8 THEN '5-8 h (up to one day)' WHEN absence_hours <= 24 THEN '9-24 h'
            ELSE 'over 24 h' END AS duration_band,
       COUNT(*) AS absence_records, ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_records,
       SUM(absence_hours) AS total_hours, ROUND(100.0 * SUM(absence_hours) / SUM(SUM(absence_hours)) OVER (), 1) AS pct_hours
FROM benchmark.uci_absence GROUP BY 1 ORDER BY MIN(absence_hours);

-- name: q22_uci_benchmark_dq
SELECT 'BU01' AS check_id, 'Row count equals the source (740)' AS check_name,
       ABS((SELECT COUNT(*) FROM benchmark.uci_absence) - 740) AS failed_records, 'FAIL_IF_NONZERO' AS rule
UNION ALL SELECT 'BU02', 'No health, lifestyle, family or disciplinary column present',
       (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = 'benchmark' AND table_name = 'uci_absence'
          AND (regexp_matches(lower(column_name), 'reason|weight|height|mass|drink|smok|disciplin|transport|education')
               OR lower(column_name) IN ('id', 'son', 'pet', 'children', 'bmi'))), 'FAIL_IF_NONZERO'
UNION ALL SELECT 'BU03', 'No IBM employee key or number (structural separation)',
       (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = 'benchmark'
          AND lower(column_name) IN ('employee_key', 'employee_number', 'department_key')), 'FAIL_IF_NONZERO'
UNION ALL SELECT 'BU04', 'Absence hours are non-negative', (SELECT COUNT(*) FROM benchmark.uci_absence WHERE absence_hours < 0), 'FAIL_IF_NONZERO'
UNION ALL SELECT 'BU05', 'Weekday code within 2-6', (SELECT COUNT(*) FROM benchmark.uci_absence WHERE day_of_week_code NOT BETWEEN 2 AND 6), 'FAIL_IF_NONZERO'
UNION ALL SELECT 'BU06', 'Records with month 0 (source quirk; excluded from monthly view)',
       (SELECT COUNT(*) FROM benchmark.uci_absence WHERE month_of_absence = 0), 'INFO'
UNION ALL SELECT 'BU07', 'Month outside 0-12', (SELECT COUNT(*) FROM benchmark.uci_absence WHERE month_of_absence NOT BETWEEN 0 AND 12), 'FAIL_IF_NONZERO';
