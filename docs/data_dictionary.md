# Data dictionary

All data in this project is **synthetic** (generated with a fixed seed). Names,
departments and times are fictional and do not describe any real employer.

## `data/raw/employees.csv`
| Column | Type | Description |
|---|---|---|
| employee_id | text | Fictional ID, `EMP001`–`EMP060` |
| employee_name | text | Fictional name |
| department | text | Operations, Finance, IT, HR, Sales, Customer Service |
| shift_start | time | Scheduled start, 08:00 or 09:00 |
| hire_date | date | Fictional hire date |

## `data/raw/attendance_raw.csv`
One row per employee per weekday (5 Jan – 27 Mar 2026), plus a small number of
intentional, documented quality issues (duplicates, a misspelled department,
inconsistent case/whitespace, a missing clock-out, a zero-length shift) so the
cleaning step has something real to fix.

| Column | Type | Description |
|---|---|---|
| employee_id / employee_name / department | text | As above |
| work_date | date | Weekday of the record |
| shift_start | time | Scheduled start |
| clock_in / clock_out | time | Empty for Absent/Leave |
| status | text | Present, Late, Absent, Leave, Remote |

## `data/processed/attendance_clean.csv`
Raw columns (normalised) plus derived fields:

| Column | Description |
|---|---|
| is_attended | 1 for Present/Late/Remote, else 0 |
| is_late | 1 when clock-in is more than 5 minutes after shift start |
| late_minutes | Minutes late beyond the 5-minute grace period |
| worked_hours | Clock-out minus clock-in, in hours |
| overtime_hours | Worked time beyond 8 hours |

## `data/processed/quality_report.json`
Row counts in/out, issue counts found during cleaning, status and department
distributions, date range and employee count.
