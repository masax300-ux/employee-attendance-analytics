"""Clean synthetic attendance data and emit a JSON data-quality report.

Usage:
    python python/clean_attendance.py \
        --input data/raw/attendance_raw.csv \
        --output data/processed/attendance_clean.csv \
        --report data/processed/quality_report.json
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

VALID_DEPARTMENTS = {"Operations", "Finance", "IT", "HR", "Sales", "Customer Service"}
DEPARTMENT_FIXES = {"finanse": "Finance", "operation": "Operations", "human resources": "HR"}
VALID_STATUSES = {"Present", "Late", "Absent", "Leave", "Remote"}
LATE_GRACE_MINUTES = 5


def parse_minutes(value: str) -> int | None:
    value = (value or "").strip()
    if not value:
        return None
    try:
        dt = datetime.strptime(value, "%H:%M")
    except ValueError:
        return None
    return dt.hour * 60 + dt.minute


def normalise_department(value: str) -> tuple[str, bool]:
    cleaned = " ".join((value or "").strip().split())
    canonical = {d.lower(): d for d in VALID_DEPARTMENTS}
    fixed = DEPARTMENT_FIXES.get(cleaned.lower(),
                                 canonical.get(cleaned.lower(), cleaned.title()))
    return fixed, fixed != value


def clean_rows(rows: list[dict]) -> tuple[list[dict], dict]:
    issues: Counter = Counter()
    seen: set[tuple] = set()
    cleaned: list[dict] = []

    for row in rows:
        key = tuple((row.get(k) or "").strip() for k in
                    ("employee_id", "work_date", "clock_in", "clock_out", "status"))
        if key in seen:
            issues["duplicate_rows_removed"] += 1
            continue
        seen.add(key)

        department, changed = normalise_department(row.get("department", ""))
        if changed:
            issues["department_values_normalised"] += 1
        if department not in VALID_DEPARTMENTS:
            issues["unknown_department"] += 1

        status = (row.get("status") or "").strip().title()
        if status != row.get("status"):
            issues["status_values_normalised"] += 1
        if status not in VALID_STATUSES:
            issues["unknown_status"] += 1

        try:
            work_date = datetime.strptime((row.get("work_date") or "").strip(), "%Y-%m-%d").date()
        except ValueError:
            issues["invalid_work_date"] += 1
            continue

        shift = parse_minutes(row.get("shift_start", ""))
        clock_in = parse_minutes(row.get("clock_in", ""))
        clock_out = parse_minutes(row.get("clock_out", ""))
        attended = status in {"Present", "Late", "Remote"}

        late_minutes = ""
        worked_hours = ""
        overtime_hours = ""
        if attended and clock_in is None:
            issues["attended_without_clock_in"] += 1
        if attended and clock_in is not None and clock_out is None:
            issues["missing_clock_out"] += 1
        if clock_in is not None and shift is not None:
            late_minutes = max(0, clock_in - shift - LATE_GRACE_MINUTES)
        if clock_in is not None and clock_out is not None:
            minutes = clock_out - clock_in
            if minutes <= 0:
                issues["non_positive_shift_length"] += 1
            else:
                worked_hours = round(minutes / 60, 2)
                overtime_hours = round(max(0, minutes - 480) / 60, 2)

        cleaned.append({
            "employee_id": (row.get("employee_id") or "").strip(),
            "employee_name": (row.get("employee_name") or "").strip(),
            "department": department,
            "work_date": work_date.isoformat(),
            "shift_start": (row.get("shift_start") or "").strip(),
            "clock_in": (row.get("clock_in") or "").strip(),
            "clock_out": (row.get("clock_out") or "").strip(),
            "status": status,
            "is_attended": int(attended),
            "is_late": int(bool(late_minutes)),
            "late_minutes": late_minutes,
            "worked_hours": worked_hours,
            "overtime_hours": overtime_hours,
        })

    cleaned.sort(key=lambda r: (r["work_date"], r["employee_id"]))
    report = {
        "input_rows": len(rows),
        "output_rows": len(cleaned),
        "issues": dict(sorted(issues.items())),
        "status_counts": dict(sorted(Counter(r["status"] for r in cleaned).items())),
        "department_counts": dict(sorted(Counter(r["department"] for r in cleaned).items())),
        "date_range": [cleaned[0]["work_date"], cleaned[-1]["work_date"]] if cleaned else [],
        "employees": len({r["employee_id"] for r in cleaned}),
    }
    return cleaned, report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/raw/attendance_raw.csv")
    parser.add_argument("--output", default="data/processed/attendance_clean.csv")
    parser.add_argument("--report", default="data/processed/quality_report.json")
    args = parser.parse_args()

    with Path(args.input).open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    cleaned, report = clean_rows(rows)

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    with Path(args.output).open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(cleaned[0]))
        writer.writeheader()
        writer.writerows(cleaned)
    Path(args.report).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
