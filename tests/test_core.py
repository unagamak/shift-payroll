import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core import (
    Shift,
    Worker,
    load_state,
    parse_attendance,
    parse_hours,
    parse_rate,
    pay_for,
    payroll,
    save_state,
    state_from_dict,
)


class TestParseHours(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse_hours("8"), 8.0)

    def test_zero(self):
        self.assertEqual(parse_hours("0"), 0.0)

    def test_float(self):
        self.assertEqual(parse_hours("7.5"), 7.5)

    def test_negative(self):
        with self.assertRaises(ValueError):
            parse_hours("-1")

    def test_not_a_number(self):
        with self.assertRaises(ValueError):
            parse_hours("abc")

    def test_none(self):
        with self.assertRaises(ValueError):
            parse_hours(None)

    def test_nan(self):
        with self.assertRaises(ValueError):
            parse_hours("nan")

    def test_inf(self):
        with self.assertRaises(ValueError):
            parse_hours("inf")


class TestParseRate(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse_rate("500"), 500.0)

    def test_zero(self):
        with self.assertRaises(ValueError):
            parse_rate("0")

    def test_negative(self):
        with self.assertRaises(ValueError):
            parse_rate("-10")

    def test_not_a_number(self):
        with self.assertRaises(ValueError):
            parse_rate("abc")

    def test_nan(self):
        with self.assertRaises(ValueError):
            parse_rate("nan")


class TestPayroll(unittest.TestCase):
    def setUp(self):
        self.workers = [
            Worker("Иванов", "монтажник", 500.0),
            Worker("Петров", "бригадир", 700.0),
        ]

    def test_pay_for(self):
        self.assertEqual(pay_for(self.workers[0], 8), 4500.0)

    def test_simple_shift(self):
        shifts = [Shift("2026-11-06", {"Иванов": 8.0, "Петров": 10.0})]
        per_person, total = payroll(self.workers, shifts)
        self.assertEqual(per_person["Иванов"], 4000.0)
        self.assertEqual(per_person["Петров"], 7000.0)
        self.assertEqual(total, 11000.0)

    def test_several_shifts(self):
        shifts = [
            Shift("2026-11-06", {"Иванов": 8.0}),
            Shift("2026-11-07", {"Иванов": 4.0}),
        ]
        per_person, total = payroll(self.workers, shifts)
        self.assertEqual(per_person["Иванов"], 6000.0)
        self.assertEqual(total, 6000.0)

    def test_unknown_name_is_ignored(self):
        shifts = [Shift("2026-11-06", {"Иванов": 8.0, "Неизвестный": 5.0})]
        _, total = payroll(self.workers, shifts)
        self.assertEqual(total, 4000.0)

    def test_no_shifts(self):
        per_person, total = payroll(self.workers, [])
        self.assertEqual(per_person["Иванов"], 0.0)
        self.assertEqual(total, 0.0)

    def test_rounding(self):
        workers = [Worker("Сидоров", "разнорабочий", 333.33)]
        shifts = [Shift("2026-11-06", {"Сидоров": 3.0})]
        per_person, _ = payroll(workers, shifts)
        self.assertEqual(per_person["Сидоров"], 999.99)


class TestAttendance(unittest.TestCase):
    def test_parse_entries(self):
        result = parse_attendance({"Иванов": "8", "Петров": "0"})
        self.assertEqual(result, {"Иванов": 8.0, "Петров": 0.0})

    def test_empty(self):
        self.assertEqual(parse_attendance({}), {})

    def test_bad_value(self):
        with self.assertRaises(ValueError):
            parse_attendance({"Иванов": "восемь"})

    def test_negative_value(self):
        with self.assertRaises(ValueError):
            parse_attendance({"Иванов": "-2"})


class TestState(unittest.TestCase):
    def test_state_from_dict(self):
        data = {
            "workers": [{"name": "Иванов", "position": "монтажник", "rate": 500.0}],
            "shifts": [{"date": "2026-11-06", "attendance": {"Иванов": 8.0}}],
        }
        workers, shifts = state_from_dict(data)
        self.assertEqual(workers, [Worker("Иванов", "монтажник", 500.0)])
        self.assertEqual(shifts, [Shift("2026-11-06", {"Иванов": 8.0})])

    def test_save_and_load(self):
        workers = [Worker("Иванов", "монтажник", 500.0)]
        shifts = [Shift("2026-11-06", {"Иванов": 8.0})]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            save_state(path, workers, shifts)
            loaded_workers, loaded_shifts = load_state(path)
        self.assertEqual(loaded_workers, workers)
        self.assertEqual(loaded_shifts, shifts)

    def test_saved_file_can_be_calculated(self):
        workers = [Worker("Иванов", "монтажник", 500.0)]
        shifts = [Shift("2026-11-06", {"Иванов": 8.0})]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            save_state(path, workers, shifts)
            loaded_workers, loaded_shifts = load_state(path)
        _, total = payroll(loaded_workers, loaded_shifts)
        self.assertEqual(total, 4000.0)


if __name__ == "__main__":
    unittest.main()
