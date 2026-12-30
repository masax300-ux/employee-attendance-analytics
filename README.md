# Employee Attendance Analytics

An end-to-end attendance-analytics portfolio project: deterministic synthetic
data generation, Python data cleaning with a JSON quality report, PostgreSQL
schema and KPI queries, and a matplotlib dashboard.

> **Honesty note:** every record here is **synthetic** (fixed seed `42`).
> No real employer or employee data is used, and the results describe the
> generated dataset only. This project builds on my experience administering
> employee and attendance data and Excel reporting since December 2020, and on
> completed training in SQL, Python and Power BI (including PL-300 exam
> preparation — not certification).

![Dashboard](docs/screenshots/dashboard.png)

## Key results (synthetic dataset)
- 60 fictional employees · 3,600 cleaned records · 5 Jan – 27 Mar 2026
- Attendance rate **92.22%** · late rate **16.33%** of attended records
- Absence rate **4.28%** · leave rate **3.50%** · remote share **10.57%**
- Average worked day **8.50 h** · total overtime **1,819.5 h**
- Cleaning removed 2 duplicates and normalised inconsistent department/status
  values; full detail in `data/processed/quality_report.json`

See [docs/findings.md](docs/findings.md) for the full analysis,
[docs/data_dictionary.md](docs/data_dictionary.md) for column definitions and
[docs/kpi_dictionary.md](docs/kpi_dictionary.md) for KPI formulas.

Excel report: [docs/employee-attendance-report.xlsx](docs/employee-attendance-report.xlsx).

## Project structure
```
python/
  generate_synthetic_data.py   # seeded data generator (CLI)
  clean_attendance.py          # cleaning + quality report (CLI)
  make_charts.py               # dashboard image from cleaned data
sql/
  01_schema.sql                # PostgreSQL tables, checks, indexes
  02_quality_checks.sql        # duplicate/missing/inconsistent checks
  03_kpis.sql                  # headline KPIs + weekly trend (LAG)
  04_department_analysis.sql   # CTEs, RANK, HAVING, rolling windows
data/raw/                      # generated employees + attendance
data/processed/                # cleaned CSV + quality_report.json
docs/                          # dictionaries, findings, screenshots
tests/                         # unittest suite
```

## How to run
```bash
python python/generate_synthetic_data.py
python python/clean_attendance.py \
  --input data/raw/attendance_raw.csv \
  --output data/processed/attendance_clean.csv \
  --report data/processed/quality_report.json
python python/make_charts.py
python -m unittest discover -s tests -v
```
Only the chart step needs `matplotlib` (`pip install -r requirements.txt`);
generation, cleaning and tests use the standard library only.
The SQL targets PostgreSQL; load `data/processed/attendance_clean.csv` into
`attendance_records` (and `data/raw/employees.csv` into `employees`) with
`\copy`, then run the queries in `sql/`.

## Skills demonstrated
Python (argparse CLIs, csv/json, deterministic generation) · data cleaning and
quality reporting · SQL (joins, CTEs, `HAVING`, window functions `RANK`/`LAG`,
rolling aggregates, `FILTER`) · KPI definition · data visualisation ·
unit testing.

## ملخص عربي
مشروع تحليل حضور موظفين ببيانات **اصطناعية بالكامل** (بذرة ثابتة)، يشمل توليد
البيانات وتنظيفها بـ Python مع تقرير جودة JSON، واستعلامات SQL لحساب مؤشرات
الحضور والتأخير والغياب والعمل الإضافي حسب القسم، ولوحة رسوم بيانية واختبارات.
لا يحتوي المشروع أي بيانات حقيقية لجهة عمل.

## Author
Mohammed Adel Saeed Ali — IT graduate (2026), employee/attendance data and
Excel reporting experience since December 2020; SQL, Python and Power BI
training completed. GitHub: https://github.com/masax300-ux

## License
MIT — see [LICENSE](LICENSE).
