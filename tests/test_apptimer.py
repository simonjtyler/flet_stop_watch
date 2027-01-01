import sys
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from apptimer import AppTimer


class AppTimerTests(unittest.TestCase):
    def test_keeps_ticking_when_a_callback_unsubscribes_itself(self):
        timer = AppTimer(interval_ms=1)
        finished = threading.Event()
        ticked_after = threading.Event()

        class Clock:
            def tick(self):
                if finished.is_set():
                    ticked_after.set()

        class Countdown:
            def tick(self):
                timer.unsubscribe(self.tick)
                finished.set()

        clock, countdown = Clock(), Countdown()
        timer.subscribe(clock.tick)
        timer.subscribe(countdown.tick)
        timer.start()
        self.addCleanup(timer.stop)

        self.assertTrue(finished.wait(2))
        ticked_after.clear()  # ignore a tick from the same pass
        self.assertTrue(ticked_after.wait(2), "the timer thread died")


if __name__ == "__main__":
    unittest.main()
