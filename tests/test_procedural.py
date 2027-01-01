"""Runs the tests in app_tests.py on the procedural version."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import app_tests
from procedural.app import main


class ProceduralPageTests(app_tests.PageTests, unittest.IsolatedAsyncioTestCase):
    main = staticmethod(main)


class ProceduralWorldClockTests(app_tests.WorldClockTests, unittest.IsolatedAsyncioTestCase):
    main = staticmethod(main)


class ProceduralStopwatchTests(app_tests.StopwatchTests, unittest.IsolatedAsyncioTestCase):
    main = staticmethod(main)


class ProceduralTimerTests(app_tests.TimerTests, unittest.IsolatedAsyncioTestCase):
    main = staticmethod(main)


if __name__ == "__main__":
    unittest.main()
