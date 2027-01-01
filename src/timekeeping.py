"""Classes that measure time. They know nothing about the screen.

Keeping them apart from the views means they can be tested without running the app.
"""

import time


class Stopwatch:
    """Measures elapsed time in seconds, and can be stopped and started again."""

    def __init__(self, clock=time.perf_counter):
        # perf_counter never jumps, but time.time() does if the computer's clock is
        # corrected. Tests pass in a fake clock so that they don't have to wait.
        self._clock = clock
        self._started_at = None  # None when stopped
        self._saved = 0.0  # seconds from earlier runs, before the last stop

    @property
    def running(self):
        return self._started_at is not None

    @property
    def elapsed(self):
        if self.running:
            return self._saved + self._clock() - self._started_at
        return self._saved

    def start(self):
        if not self.running:
            self._started_at = self._clock()

    def stop(self):
        elapsed = self.elapsed
        self._started_at = None
        self._saved = elapsed

    def reset(self):
        self._started_at = None
        self._saved = 0.0


class Countdown:
    """Counts down from a duration in seconds, using a stopwatch."""

    def __init__(self, duration, clock=time.perf_counter):
        self.duration = duration
        self._stopwatch = Stopwatch(clock)

    @property
    def running(self):
        return self._stopwatch.running

    @property
    def remaining(self):
        return max(0.0, self.duration - self._stopwatch.elapsed)

    @property
    def finished(self):
        return self.remaining == 0

    def start(self):
        self._stopwatch.start()

    def pause(self):
        self._stopwatch.stop()

    def reset(self):
        self._stopwatch.reset()
