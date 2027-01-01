"""Tells the views when to redraw."""

import threading
import time
import logging

logging.basicConfig(level=logging.ERROR)


class AppTimer:
    """Calls every subscriber at a regular interval, from a background thread.

    It only says when to redraw. The classes in timekeeping.py measure the time,
    so a late or missed tick never makes a timer wrong.
    """

    def __init__(self, interval_ms=100):
        self.interval = interval_ms / 1000.0
        self._running = False
        self._thread = None
        self._subscribers = set()

    def start(self):
        """Start calling the subscribers."""
        if not self._running:
            self._running = True
            self._thread = threading.Thread(target=self._run, daemon=True)
            self._thread.start()

    def stop(self):
        """Stop, and wait for the thread to finish."""
        self._running = False
        if self._thread:
            self._thread.join()

    def subscribe(self, callback):
        """Call this function on every tick from now on."""
        self._subscribers.add(callback)

    def unsubscribe(self, callback):
        """Stop calling this function."""
        self._subscribers.discard(callback)

    def _run(self):
        """Call every subscriber, sleep, and repeat. This runs in the thread."""
        while self._running:
            for callback in list(self._subscribers):  # callbacks may unsubscribe
                logging.info(f"Timer callback for: {callback.__self__}")
                try:
                    callback()
                except Exception as e:
                    logging.error(f"Error occurred in timer callback: {e}")
            time.sleep(self.interval)
