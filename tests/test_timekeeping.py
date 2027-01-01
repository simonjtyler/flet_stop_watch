import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from timekeeping import Countdown, Stopwatch, now


class FakeClock:
    """A clock that only moves when a test tells it to."""

    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class NowTests(unittest.TestCase):
    def test_moves_forwards_in_seconds(self):
        before = now()
        time.sleep(0.05)
        elapsed = now() - before
        self.assertGreater(elapsed, 0.01)
        self.assertLess(elapsed, 5)  # a busy computer can take longer than we asked


class StopwatchTests(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.stopwatch = Stopwatch(self.clock)

    def test_starts_at_zero(self):
        self.assertEqual(self.stopwatch.elapsed, 0)
        self.assertFalse(self.stopwatch.running)

    def test_measures_time_while_running(self):
        self.stopwatch.start()
        self.clock.advance(5)
        self.assertEqual(self.stopwatch.elapsed, 5)

    def test_time_spent_stopped_is_not_counted(self):
        self.stopwatch.start()
        self.clock.advance(5)
        self.stopwatch.stop()
        self.clock.advance(60)
        self.stopwatch.start()
        self.clock.advance(2)
        self.assertEqual(self.stopwatch.elapsed, 7)

    def test_starting_twice_does_not_lose_time(self):
        self.stopwatch.start()
        self.clock.advance(5)
        self.stopwatch.start()
        self.assertEqual(self.stopwatch.elapsed, 5)

    def test_reset_stops_and_clears(self):
        self.stopwatch.start()
        self.clock.advance(5)
        self.stopwatch.reset()
        self.assertEqual(self.stopwatch.elapsed, 0)
        self.assertFalse(self.stopwatch.running)


class CountdownTests(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.countdown = Countdown(10, self.clock)

    def test_counts_down_while_running(self):
        self.countdown.start()
        self.clock.advance(4)
        self.assertEqual(self.countdown.remaining, 6)
        self.assertFalse(self.countdown.finished)

    def test_time_spent_paused_is_not_counted(self):
        self.countdown.start()
        self.clock.advance(4)
        self.countdown.pause()
        self.clock.advance(60)
        self.assertEqual(self.countdown.remaining, 6)

    def test_finishes_at_zero_and_never_goes_below(self):
        self.countdown.start()
        self.clock.advance(11)
        self.assertEqual(self.countdown.remaining, 0)
        self.assertTrue(self.countdown.finished)

    def test_reset_restores_the_duration(self):
        self.countdown.start()
        self.clock.advance(11)
        self.countdown.reset()
        self.assertEqual(self.countdown.remaining, 10)
        self.assertFalse(self.countdown.running)


if __name__ == "__main__":
    unittest.main()
