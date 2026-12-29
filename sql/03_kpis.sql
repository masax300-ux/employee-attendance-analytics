-- Headline KPIs (definitions in docs/kpi_dictionary.md)

SELECT
    COUNT(*)                                            AS scheduled_records,
    COUNT(DISTINCT employee_id)                         AS employees,
    ROUND(100.0 * AVG(is_attended), 2)                  AS attendance_rate_pct,
    ROUND(100.0 * SUM(is_late) / NULLIF(SUM(is_attended), 0), 2)
                                                        AS late_rate_of_attended_pct,
    ROUND(100.0 * AVG(CASE WHEN status = 'Absent' THEN 1 ELSE 0 END), 2)
                                                        AS absence_rate_pct,
    ROUND(100.0 * AVG(CASE WHEN status = 'Leave' THEN 1 ELSE 0 END), 2)
                                                        AS leave_rate_pct,
    ROUND(AVG(worked_hours), 2)                         AS avg_worked_hours,
    ROUND(SUM(overtime_hours), 1)                       AS total_overtime_hours,
    ROUND(AVG(late_minutes) FILTER (WHERE is_late = 1), 1)
                                                        AS avg_late_minutes_when_late
FROM attendance_records;

-- Weekly trend with week-over-week change (window function)
WITH weekly AS (
    SELECT DATE_TRUNC('week', work_date)::date AS week_start,
           COUNT(*) AS records,
           ROUND(100.0 * AVG(is_attended), 2) AS attendance_rate_pct,
           ROUND(100.0 * SUM(is_late) / NULLIF(SUM(is_attended), 0), 2)
               AS late_rate_pct
    FROM attendance_records
    GROUP BY 1
)
SELECT week_start, records, attendance_rate_pct, late_rate_pct,
       attendance_rate_pct - LAG(attendance_rate_pct) OVER (ORDER BY week_start)
           AS attendance_change_pp
FROM weekly
ORDER BY week_start;
