-- TalentIQ | 09_benchmarks_jolts.sql | DuckDB
-- External benchmark: U.S. Bureau of Labor Statistics, JOLTS (public domain; cite BLS). Seasonally adjusted national
-- monthly rates (percent of employment) for selected series, 2015 onwards.
-- Kept in its own schema (benchmark). NEVER joined to IBM employees and NEVER used as a model feature.
-- Comparability caveat: IBM's 16.1% is a share of one undated snapshot, not an annual rate, and IBM is fictional.
-- JOLTS gives real-world context for the size of turnover, not a target for the IBM data.

CREATE SCHEMA IF NOT EXISTS benchmark;
CREATE OR REPLACE TABLE benchmark.jolts_series AS
SELECT * FROM read_csv('01_Raw_Datasets/bls_jolts/jolts_series.csv', header = true, all_varchar = true);
CREATE OR REPLACE TABLE benchmark.jolts_rate AS
SELECT series_id, CAST(year AS INTEGER) AS year, CAST(month AS INTEGER) AS month, CAST(rate_pct AS DOUBLE) AS rate_pct,
       COALESCE(footnote_code, '') AS footnote_code   -- 'P' = preliminary in BLS files; subject to revision
FROM read_csv('01_Raw_Datasets/bls_jolts/jolts_selected.csv', header = true, all_varchar = true);

-- name: q23_jolts_annual
-- Annual figure = sum of the 12 monthly rates: an approximation of annual turnover. BLS also publishes official
-- annual rates; quote those, not this sum, if an exact annual figure is needed. Complete years only.
SELECT r.year, r.series_id, s.series_title, COUNT(*) AS months,
       ROUND(AVG(r.rate_pct), 2) AS avg_monthly_rate_pct,
       ROUND(SUM(r.rate_pct), 1) AS annual_rate_pct
FROM benchmark.jolts_rate r JOIN benchmark.jolts_series s USING (series_id)
GROUP BY 1, 2, 3 HAVING COUNT(*) = 12 ORDER BY 2, 1;

-- name: q24_jolts_latest
SELECT r.series_id, s.series_title, r.year, r.month, r.rate_pct, r.footnote_code
FROM benchmark.jolts_rate r JOIN benchmark.jolts_series s USING (series_id)
QUALIFY ROW_NUMBER() OVER (PARTITION BY r.series_id ORDER BY r.year DESC, r.month DESC) = 1 ORDER BY 1;

-- name: q25_jolts_benchmark_dq
SELECT 'BJ01' AS check_id, 'All 7 requested series present' AS check_name,
       7 - (SELECT COUNT(DISTINCT series_id) FROM benchmark.jolts_rate) AS failed_records, 'FAIL_IF_NONZERO' AS rule
UNION ALL SELECT 'BJ02', 'Every series has a title', (SELECT COUNT(*) FROM (SELECT DISTINCT series_id FROM benchmark.jolts_rate) r
       LEFT JOIN benchmark.jolts_series s USING (series_id) WHERE s.series_title IS NULL), 'FAIL_IF_NONZERO'
UNION ALL SELECT 'BJ03', 'Rates within 0-20%', (SELECT COUNT(*) FROM benchmark.jolts_rate WHERE rate_pct NOT BETWEEN 0 AND 20), 'FAIL_IF_NONZERO'
UNION ALL SELECT 'BJ04', 'No duplicate series-month', (SELECT COUNT(*) - COUNT(DISTINCT (series_id, year, month)) FROM benchmark.jolts_rate), 'FAIL_IF_NONZERO'
UNION ALL SELECT 'BJ05', 'Gaps inside complete years (excluding latest year)',
       (SELECT COUNT(*) FROM (SELECT series_id, year, COUNT(*) n FROM benchmark.jolts_rate
          WHERE year < (SELECT MAX(year) FROM benchmark.jolts_rate) GROUP BY 1, 2) WHERE n <> 12), 'FAIL_IF_NONZERO'
UNION ALL SELECT 'BJ06', 'No IBM employee key or number (structural separation)',
       (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = 'benchmark'
          AND lower(column_name) IN ('employee_key', 'employee_number', 'department_key')), 'FAIL_IF_NONZERO'
UNION ALL SELECT 'BJ07', 'Values marked preliminary by BLS (footnote P)',
       (SELECT COUNT(*) FROM benchmark.jolts_rate WHERE footnote_code = 'P'), 'INFO';
