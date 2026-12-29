-- Data-quality checks. Each query should return zero rows on clean data,
-- except the summary counts at the end.

-- 1) Duplicate employee-days
SELECT employee_id, work_date, COUNT(*) AS copies
FROM attendance_records
GROUP BY employee_id, work_date
HAVING COUNT(*) > 1;

-- 2) Attended without a clock-in
SELECT *
FROM attendance_records
WHERE is_attended = 1 AND clock_in IS NULL;

-- 3) Attended without a clock-out
SELECT *
FROM attendance_records
WHERE is_attended = 1 AND clock_out IS NULL;

-- 4) Non-positive shift length
SELECT *
FROM attendance_records
WHERE clock_in IS NOT NULL AND clock_out IS NOT NULL
  AND clock_out <= clock_in;

-- 5) Status inconsistent with lateness flag
SELECT *
FROM attendance_records
WHERE (status = 'Late' AND is_late = 0)
   OR (status = 'Absent' AND clock_in IS NOT NULL);

-- 6) Summary counts by status
SELECT status, COUNT(*) AS records,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_records
FROM attendance_records
GROUP BY status
ORDER BY records DESC;
