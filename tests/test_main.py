import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from main import Worker, Shift, parse_hours, parse_rate, pay_for, payroll


class TestParsing(unittest.TestCase):
    def test_parse_hours_valid(self):
        self.assertEqual(parse_hours("8"), 8.0)

    def test_parse_hours_negative(self):
        with self.assertRaises(ValueError):
            parse_hours("-1")

    def test_parse_hours_invalid(self):
        with self.assertRaises(ValueError):
            parse_hours("abc")

    def test_parse_rate_valid(self):
        self.assertEqual(parse_rate("500"), 500.0)

    def test_parse_rate_zero(self):
        with self.assertRaises(ValueError):
            parse_rate("0")

    def test_parse_rate_invalid(self):
        with self.assertRaises(ValueError):
            parse_rate("abc")


class TestPayroll(unittest.TestCase):
    def setUp(self):
        self.workers = [
            Worker("Иванов", "монтажник", 500.0),
            Worker("Петров", "бригадир", 700.0),
        ]

    def test_pay_for(self):
        self.assertEqual(pay_for(self.workers[0], 8), 4000.0)

    def test_payroll_simple(self):
        shifts = [Shift("2026-11-06", {"Иванов": 8.0, "Петров": 10.0})]
        per, total = payroll(self.workers, shifts)
        self.assertEqual(per["Иванов"], 4000.0)
        self.assertEqual(per["Петров"], 7000.0)
        self.assertEqual(total, 11000.0)

    def test_payroll_ignores_unknown(self):
        shifts = [Shift("2026-11-06", {"Иванов": 8.0, "Неизвестный": 5.0})]
        per, total = payroll(self.workers, shifts)
        self.assertEqual(total, 4000.0)

    def test_payroll_no_shifts(self):
        per, total = payroll(self.workers, [])
        self.assertEqual(total, 0.0)


if __name__ == "__main__":
    unittest.main()
