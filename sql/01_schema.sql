-- Employee Attendance Analytics — PostgreSQL schema
-- Synthetic portfolio data only; no real employer records.

CREATE TABLE IF NOT EXISTS employees (
    employee_id   TEXT PRIMARY KEY,
    employee_name TEXT NOT NULL,
    department    TEXT NOT NULL CHECK (department IN
        ('Operations','Finance','IT','HR','Sales','Customer Service')),
    shift_start   TIME NOT NULL,
    hire_date     DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS attendance_records (
    employee_id    TEXT NOT NULL REFERENCES employees(employee_id),
    work_date      DATE NOT NULL,
    shift_start    TIME NOT NULL,
    clock_in       TIME,
    clock_out      TIME,
    status         TEXT NOT NULL CHECK (status IN
        ('Present','Late','Absent','Leave','Remote')),
    is_attended    SMALLINT NOT NULL CHECK (is_attended IN (0,1)),
    is_late        SMALLINT NOT NULL CHECK (is_late IN (0,1)),
    late_minutes   INTEGER CHECK (late_minutes IS NULL OR late_minutes >= 0),
    worked_hours   NUMERIC(5,2) CHECK (worked_hours IS NULL OR worked_hours > 0),
    overtime_hours NUMERIC(5,2) CHECK (overtime_hours IS NULL OR overtime_hours >= 0),
    PRIMARY KEY (employee_id, work_date)
);

CREATE INDEX IF NOT EXISTS idx_attendance_date
    ON attendance_records (work_date);
CREATE INDEX IF NOT EXISTS idx_attendance_status
    ON attendance_records (status);
