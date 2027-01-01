import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from helpers import format_time, match_time_format


class FormatTimeTests(unittest.TestCase):
    def test_hours_minutes_seconds(self):
        self.assertEqual(format_time(3723.5), "01:02:03.500")

    def test_fewer_decimal_places(self):
        self.assertEqual(format_time(10.1, decimal_places=1), "00:00:10.1")

    def test_without_decimals(self):
        self.assertEqual(format_time(61.9, show_ms=False), "00:01:01")

    def test_rounding_up_carries_into_minutes_and_hours(self):
        self.assertEqual(format_time(59.9996), "00:01:00.000")
        self.assertEqual(format_time(3599.9996), "01:00:00.000")


class MatchTimeFormatTests(unittest.TestCase):
    def test_accepted_formats(self):
        self.assertEqual(match_time_format("90"), 90)
        self.assertEqual(match_time_format("1:30"), 90)
        self.assertEqual(match_time_format("1:01:30.5"), 3690.5)
        self.assertEqual(match_time_format(".5"), 0.5)

    def test_anything_else_gives_none(self):
        self.assertIsNone(match_time_format("abc"))
        self.assertIsNone(match_time_format("-5"))
        self.assertIsNone(match_time_format("1:75"))
        self.assertIsNone(match_time_format("9" * 400))


if __name__ == "__main__":
    unittest.main()
