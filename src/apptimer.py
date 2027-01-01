import threading
import time
import logging

logging.basicConfig(level=logging.ERROR)


class AppTimer:
    def __init__(self, interval_ms=100):
        self.interval = interval_ms / 1000.0
        self._running = False
        self._thread = None
        self._subscribers = set()

    def start(self):
        if not self._running:
            self._running = True
            self._thread = threading.Thread(target=self._run, daemon=True)
            self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join()

    def subscribe(self, callback):
        self._subscribers.add(callback)

    def unsubscribe(self, callback):
        self._subscribers.discard(callback)

    def time(self):
        """Return the current time in seconds since the epoch.
        Just a convenience wrapper around time.time() - saves some imports!"""
        return time.time()

    def _run(self):
        while self._running:
            for callback in list(self._subscribers):  # callbacks may unsubscribe
                logging.info(f"Timer callback for: {callback.__self__}")
                try:
                    callback()
                except Exception as e:
                    logging.error(f"Error occurred in timer callback: {e}")
            time.sleep(self.interval)
