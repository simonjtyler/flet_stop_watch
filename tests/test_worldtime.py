"""Tests for working out the time in other cities."""

import sys
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from worldtime import CITIES, time_in


def melbourne(*date_and_time):
    """A time in Melbourne, so that the tests don't depend on where they are run."""
    return datetime(*date_and_time, tzinfo=ZoneInfo("Australia/Melbourne"))


class TimeInTests(unittest.TestCase):
    def test_same_day(self):
        self.assertEqual(time_in("Tokyo", melbourne(2027, 1, 2, 12, 30)), "10:30")

    def test_yesterday(self):
        now = melbourne(2027, 1, 2, 9, 0)
        self.assertEqual(time_in("New York", now), "17:00 yesterday")

    def test_tomorrow(self):
        now = melbourne(2027, 1, 2, 23, 0)
        self.assertEqual(time_in("Auckland", now), "01:00 tomorrow")

    def test_half_hour_zone(self):
        self.assertEqual(time_in("Delhi", melbourne(2027, 1, 2, 12, 0)), "06:30")

    def test_summer_time(self):
        # London is 11 hours behind Melbourne in January, but only 9 in July
        self.assertEqual(time_in("London", melbourne(2027, 1, 2, 12, 0)), "01:00")
        self.assertEqual(time_in("London", melbourne(2027, 7, 2, 12, 0)), "03:00")

    def test_every_city_is_in_the_time_zone_database(self):
        for city in CITIES:
            with self.subTest(city):
                time_in(city, melbourne(2027, 1, 2, 12, 0))


if __name__ == "__main__":
    unittest.main()
