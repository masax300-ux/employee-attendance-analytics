-- Department comparison with ranking (CTE + window functions)

WITH dept AS (
    SELECT e.department,
           COUNT(*) AS records,
           ROUND(100.0 * AVG(a.is_attended), 1) AS attendance_rate_pct,
           ROUND(100.0 * SUM(a.is_late) / NULLIF(SUM(a.is_attended), 0), 1)
               AS late_rate_of_attended_pct,
           ROUND(SUM(a.overtime_hours), 1) AS overtime_hours,
           ROUND(AVG(a.worked_hours), 2) AS avg_worked_hours
    FROM attendance_records a
    JOIN employees e USING (employee_id)
    GROUP BY e.department
)
SELECT *,
       RANK() OVER (ORDER BY attendance_rate_pct DESC) AS attendance_rank,
       RANK() OVER (ORDER BY late_rate_of_attended_pct ASC) AS punctuality_rank
FROM dept
ORDER BY attendance_rate_pct DESC;

-- Employees with the most late arrivals (HAVING filters after grouping)
SELECT employee_id,
       SUM(is_late) AS late_days,
       SUM(CASE WHEN status = 'Absent' THEN 1 ELSE 0 END) AS absent_days,
       ROUND(AVG(late_minutes) FILTER (WHERE is_late = 1), 1) AS avg_late_minutes
FROM attendance_records
GROUP BY employee_id
HAVING SUM(is_late) >= 10
ORDER BY late_days DESC, absent_days DESC
LIMIT 10;

-- Rolling 4-week attendance rate per department
WITH weekly AS (
    SELECT e.department,
           DATE_TRUNC('week', a.work_date)::date AS week_start,
           AVG(a.is_attended) AS attendance_rate
    FROM attendance_records a
    JOIN employees e USING (employee_id)
    GROUP BY e.department, 2
)
SELECT department, week_start,
       ROUND(100.0 * attendance_rate, 1) AS attendance_rate_pct,
       ROUND(100.0 * AVG(attendance_rate) OVER (
           PARTITION BY department ORDER BY week_start
           ROWS BETWEEN 3 PRECEDING AND CURRENT ROW), 1)
           AS rolling_4w_attendance_pct
FROM weekly
ORDER BY department, week_start;
