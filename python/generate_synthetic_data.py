"""Generate deterministic synthetic employee-attendance data.

All records are fictional and created for portfolio demonstration only.
No real employer or employee data is used.
"""
from __future__ import annotations

import argparse
import csv
import random
from datetime import date, time, timedelta
from pathlib import Path

SEED = 42
DEPARTMENTS = ["Operations", "Finance", "IT", "HR", "Sales", "Customer Service"]
FIRST_NAMES = ["Amina", "Omar", "Layla", "Yusuf", "Sara", "Karim", "Nour", "Hassan",
               "Mariam", "Tariq", "Huda", "Bilal", "Rania", "Samir", "Dina", "Faris"]
LAST_NAMES = ["Haddad", "Nasser", "Aziz", "Rahman", "Saleh", "Khalil", "Mansour",
              "Farouk", "Hakim", "Sharif", "Nasr", "Qureshi"]


def build_employees(rng: random.Random, count: int = 60) -> list[dict]:
    employees = []
    for i in range(1, count + 1):
        employees.append({
            "employee_id": f"EMP{i:03d}",
            "employee_name": f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
            "department": DEPARTMENTS[(i - 1) % len(DEPARTMENTS)],
            "shift_start": "08:00" if i % 3 else "09:00",
            "hire_date": date(2021, 1, 1) + timedelta(days=rng.randrange(0, 1400)),
        })
    return employees


def fmt(t: time) -> str:
    return t.strftime("%H:%M")


def add_minutes(t: time, minutes: int) -> time:
    base = t.hour * 60 + t.minute + minutes
    base %= 24 * 60
    return time(base // 60, base % 60)


def generate(output: Path, employees_output: Path | None = None) -> int:
    rng = random.Random(SEED)
    employees = build_employees(rng)
    start, end = date(2026, 1, 5), date(2026, 3, 27)  # weekdays only
    rows: list[dict] = []
    day = start
    while day <= end:
        if day.weekday() < 5:
            for emp in employees:
                roll = rng.random()
                shift = time.fromisoformat(emp["shift_start"])
                if roll < 0.045:
                    status, clock_in, clock_out = "Absent", "", ""
                elif roll < 0.085:
                    status, clock_in, clock_out = "Leave", "", ""
                else:
                    late = rng.random() < 0.16
                    offset = rng.randint(6, 55) if late else rng.randint(-18, 5)
                    worked = rng.randint(455, 565)
                    ci = add_minutes(shift, offset)
                    co = add_minutes(ci, worked)
                    status = "Remote" if rng.random() < 0.10 else ("Late" if late else "Present")
                    clock_in, clock_out = fmt(ci), fmt(co)
                rows.append({
                    "employee_id": emp["employee_id"],
                    "employee_name": emp["employee_name"],
                    "department": emp["department"],
                    "work_date": day.isoformat(),
                    "shift_start": emp["shift_start"],
                    "clock_in": clock_in,
                    "clock_out": clock_out,
                    "status": status,
                })
        day += timedelta(days=1)

    # --- Intentional, documented quality issues for the cleaning step ---
    rng.shuffle(rows)
    rows[0]["department"] = " operations "          # whitespace + case
    rows[1]["department"] = "Finanse"               # misspelled department
    rows[2]["status"] = "present"                   # case inconsistency
    if rows[3]["clock_in"]:
        rows[3]["clock_out"] = ""                   # missing clock-out
    if rows[4]["clock_in"]:
        rows[4]["clock_out"] = rows[4]["clock_in"]  # zero-length shift
    rows.append(dict(rows[5]))                      # exact duplicate
    rows.append(dict(rows[6]))                      # exact duplicate
    rows.sort(key=lambda r: (r["work_date"], r["employee_id"]))

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    if employees_output:
        employees_output.parent.mkdir(parents=True, exist_ok=True)
        with employees_output.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(employees[0]))
            writer.writeheader()
            writer.writerows(employees)
    return len(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="data/raw/attendance_raw.csv")
    parser.add_argument("--employees-output", default="data/raw/employees.csv")
    args = parser.parse_args()
    n = generate(Path(args.output), Path(args.employees_output))
    print(f"Wrote {n} synthetic attendance rows to {args.output}")


if __name__ == "__main__":
    main()
