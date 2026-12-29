import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from clean_attendance import clean_rows, normalise_department, parse_minutes  # noqa: E402
from generate_synthetic_data import generate  # noqa: E402


def row(**overrides):
    base = {"employee_id": "EMP001", "employee_name": "Test Person",
            "department": "Operations", "work_date": "2026-01-05",
            "shift_start": "08:00", "clock_in": "08:20", "clock_out": "16:50",
            "status": "Late"}
    base.update(overrides)
    return base


class TestCleanAttendance(unittest.TestCase):
    def test_parse_minutes(self):
        self.assertEqual(parse_minutes("08:30"), 510)
        self.assertIsNone(parse_minutes(""))
        self.assertIsNone(parse_minutes("25:99"))

    def test_normalise_department(self):
        self.assertEqual(normalise_department(" operations ")[0], "Operations")
        self.assertEqual(normalise_department("Finanse")[0], "Finance")
        self.assertEqual(normalise_department("IT")[0], "IT")

    def test_late_and_worked_hours(self):
        cleaned, _ = clean_rows([row()])
        self.assertEqual(cleaned[0]["late_minutes"], 15)  # 20 min - 5 grace
        self.assertEqual(cleaned[0]["is_late"], 1)
        self.assertEqual(cleaned[0]["worked_hours"], 8.5)
        self.assertEqual(cleaned[0]["overtime_hours"], 0.5)

    def test_duplicate_removed_and_counted(self):
        cleaned, report = clean_rows([row(), row()])
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(report["issues"]["duplicate_rows_removed"], 1)

    def test_missing_clock_out_flagged(self):
        _, report = clean_rows([row(clock_out="")])
        self.assertEqual(report["issues"]["missing_clock_out"], 1)

    def test_absent_not_attended(self):
        cleaned, _ = clean_rows([row(status="Absent", clock_in="", clock_out="")])
        self.assertEqual(cleaned[0]["is_attended"], 0)

    def test_generator_is_deterministic(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.csv", Path(tmp) / "b.csv"
            n1, n2 = generate(a), generate(b)
            self.assertEqual(n1, n2)
            self.assertEqual(a.read_bytes(), b.read_bytes())


if __name__ == "__main__":
    unittest.main()
