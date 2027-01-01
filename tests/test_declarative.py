"""Runs the tests in app_tests.py on the declarative version."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import app_tests
from declarative.app import main


class DeclarativePageTests(app_tests.PageTests, unittest.IsolatedAsyncioTestCase):
    main = staticmethod(main)


class DeclarativeWorldClockTests(app_tests.WorldClockTests, unittest.IsolatedAsyncioTestCase):
    main = staticmethod(main)


class DeclarativeStopwatchTests(app_tests.StopwatchTests, unittest.IsolatedAsyncioTestCase):
    main = staticmethod(main)


class DeclarativeTimerTests(app_tests.TimerTests, unittest.IsolatedAsyncioTestCase):
    main = staticmethod(main)


if __name__ == "__main__":
    unittest.main()
