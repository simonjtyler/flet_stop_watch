"""Tests that use the whole app as a person would, by clicking and typing."""

import asyncio
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import flet as ft
from fake_window import FakeWindow
from main import main


class AppTestCase(unittest.IsolatedAsyncioTestCase):
    """Opens the app before each test."""

    async def asyncSetUp(self):
        self.window = FakeWindow(main)

    def assertShows(self, words):
        self.assertTrue(self.window.shows(words), f"{words!r} is not shown")

    def assertNotShows(self, words):
        self.assertFalse(self.window.shows(words), f"{words!r} is shown")


class PageTests(AppTestCase):
    async def test_opens_on_the_clock(self):
        self.assertShows("Current Time")
        self.assertNotShows("Add Timer")

    async def test_tabs_change_the_page(self):
        await self.window.click("Timer")
        self.assertShows("Add Timer")
        self.assertNotShows("Current Time")

    async def test_title_is_the_same_after_coming_back(self):
        title = self.window.page.appbar.title
        first_title = title.value
        await self.window.click("Timer")
        await self.window.click("Clock")
        self.assertEqual(title.value, first_title)

    async def test_closing_stops_all_the_redrawing(self):
        await self.window.click("Stopwatch")
        await self.window.click("Start")
        await self.window.click("Timer")
        await self.window.type("Duration (seconds)", "60")
        await self.window.click("Add Timer")
        await self.window.click("Start")
        await self.window.close()
        redrawing = [t for t in asyncio.all_tasks() if "._redraw()" in str(t)]
        self.assertEqual(redrawing, [])

    async def test_matches_the_device_until_the_button_is_clicked(self):
        page = self.window.page
        self.assertEqual(page.theme_mode, ft.ThemeMode.SYSTEM)
        page.platform_brightness = ft.Brightness.DARK
        await self.window.click("Light or dark mode")
        self.assertEqual(page.theme_mode, ft.ThemeMode.LIGHT)

    async def test_light_and_dark_mode(self):
        await self.window.click("Light or dark mode")
        self.assertEqual(self.window.page.theme_mode, ft.ThemeMode.DARK)
        await self.window.click("Light or dark mode")
        self.assertEqual(self.window.page.theme_mode, ft.ThemeMode.LIGHT)


class StopwatchTests(AppTestCase):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        await self.window.click("Stopwatch")

    async def test_start_stop_and_reset(self):
        self.assertShows("00:00:00.000")
        await self.window.click("Start")
        await asyncio.sleep(0.1)
        self.assertNotShows("00:00:00.000")
        await self.window.click("Stop")
        self.assertShows("Start")
        await self.window.click("Reset")
        self.assertShows("00:00:00.000")

    async def test_laps_can_be_added_and_deleted(self):
        await self.window.click("Start")
        await self.window.click("Lap")
        self.assertShows("Laps:")
        await self.window.click("Delete lap")
        self.assertNotShows("Laps:")

    async def test_newest_lap_is_first(self):
        await self.window.click("Start")
        for _ in range(3):
            await self.window.click("Lap")
            await asyncio.sleep(0.01)
        app = self.window.page.controls[0]
        laps = app.stopwatch_view.laps_display.controls
        times = [lap.lap_time for lap in laps]
        self.assertEqual(times, sorted(times, reverse=True))

    async def test_lap_does_nothing_until_started(self):
        await self.window.click("Lap")
        self.assertNotShows("Laps:")


class TimerTests(AppTestCase):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        await self.window.click("Timer")

    async def add_timer(self, duration):
        await self.window.type("Duration (seconds)", duration)
        await self.window.click("Add Timer")

    def time_shown(self):
        app = self.window.page.controls[0]
        return app.stopwatch_view.elapsed_time_display.value

    async def test_add_and_delete(self):
        await self.add_timer("1:30")
        self.assertShows("00:01:30.0")
        await self.window.click("Delete")
        self.assertNotShows("00:01:30.0")

    async def test_slash_becomes_a_colon(self):
        await self.window.type("Duration (seconds)", "1/30")
        self.assertShows("1:30")
        await self.window.click("Add Timer")
        self.assertShows("00:01:30.0")

    async def test_bad_duration_shows_an_error(self):
        await self.add_timer("abc")
        self.assertShows("Expecting positive s, m:s, or h:m:s")
        self.assertNotShows("Delete")

    async def test_pause_and_resume(self):
        await self.add_timer("60")
        await self.window.click("Start")
        await self.window.click("Pause")
        self.assertShows("Resume")
        await self.window.click("Resume")
        self.assertShows("Pause")

    async def test_runs_out_and_can_be_reset(self):
        await self.add_timer("0.1")
        await self.window.click("Start")
        await self.window.wait_for("Time's up!")
        self.assertNotShows("Pause")
        await self.window.click("Reset")
        self.assertShows("00:00:00.1")

    async def test_stopwatch_keeps_going_when_a_timer_runs_out(self):
        await self.window.click("Stopwatch")
        await self.window.click("Start")
        await self.window.click("Timer")
        await self.add_timer("0.1")
        await self.window.click("Start")
        await self.window.wait_for("Time's up!")
        await self.window.click("Stopwatch")
        before = self.time_shown()
        await asyncio.sleep(0.1)
        self.assertNotEqual(self.time_shown(), before)


if __name__ == "__main__":
    unittest.main()
