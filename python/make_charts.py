"""Build a dashboard image from the cleaned synthetic attendance data."""
from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

TEAL, NAVY, AMBER, GREY = "#0e7c7b", "#17365d", "#e8a33d", "#8a94a6"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/processed/attendance_clean.csv")
    parser.add_argument("--output", default="docs/screenshots/dashboard.png")
    args = parser.parse_args()

    with Path(args.input).open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    dept_total, dept_attended, dept_overtime = Counter(), Counter(), defaultdict(float)
    weekly_late, weekly_total = Counter(), Counter()
    for r in rows:
        dept_total[r["department"]] += 1
        dept_attended[r["department"]] += int(r["is_attended"])
        if r["overtime_hours"]:
            dept_overtime[r["department"]] += float(r["overtime_hours"])
        iso = date.fromisoformat(r["work_date"]).isocalendar()
        key = f"{iso.year}-W{iso.week:02d}"
        weekly_total[key] += 1
        weekly_late[key] += int(r["is_late"])

    departments = sorted(dept_total)
    attendance_rate = [100 * dept_attended[d] / dept_total[d] for d in departments]
    status_counts = Counter(r["status"] for r in rows)
    weeks = sorted(weekly_total)
    late_rate = [100 * weekly_late[w] / weekly_total[w] for w in weeks]

    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    fig.suptitle("Employee Attendance Analytics — synthetic data only",
                 fontsize=15, fontweight="bold", color=NAVY)

    ax = axes[0][0]
    ax.barh(departments, attendance_rate, color=TEAL)
    ax.set_xlim(80, 100)
    ax.set_xlabel("Attendance rate (%)")
    ax.set_title("Attendance rate by department")
    for i, v in enumerate(attendance_rate):
        ax.text(v + 0.2, i, f"{v:.1f}%", va="center", fontsize=9)

    ax = axes[0][1]
    labels = ["Present", "Late", "Remote", "Absent", "Leave"]
    ax.bar(labels, [status_counts.get(x, 0) for x in labels],
           color=[TEAL, AMBER, NAVY, "#c0392b", GREY])
    ax.set_title("Records by status")
    ax.set_ylabel("Records")

    ax = axes[1][0]
    ax.plot(weeks, late_rate, marker="o", color=AMBER, linewidth=2)
    ax.set_title("Late-arrival rate by ISO week (%)")
    ax.tick_params(axis="x", rotation=45, labelsize=8)
    ax.grid(axis="y", alpha=0.3)

    ax = axes[1][1]
    ax.barh(departments, [dept_overtime[d] for d in departments], color=NAVY)
    ax.set_xlabel("Overtime hours (total)")
    ax.set_title("Overtime hours by department")

    fig.tight_layout(rect=[0, 0, 1, 0.94])
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=160)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
