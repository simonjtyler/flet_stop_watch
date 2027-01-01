"""Tests that use the whole app as a person would, by clicking and typing.

Both versions of the app must pass these. test_procedural.py and test_declarative.py run
them, each with its own version.
"""

import asyncio

import flet as ft
from fake_window import FakeWindow


class AppTests:
    """Opens the app before each test."""

    main = None  # the function that starts the app, set in the files that run these tests

    async def asyncSetUp(self):
        self.window = FakeWindow(self.main)

    def assertShows(self, words):
        self.assertTrue(self.window.shows(words), f"{words!r} is not shown")

    def assertNotShows(self, words):
        self.assertFalse(self.window.shows(words), f"{words!r} is shown")


class PageTests(AppTests):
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
        running = [task.get_coro().__name__ for task in asyncio.all_tasks()]
        self.assertNotIn("_redraw", running)  # its name in the procedural version
        self.assertNotIn("redraw", running)  # and in the declarative one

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


class WorldClockTests(AppTests):
    async def test_add_and_delete_a_city(self):
        self.assertNotShows("Tokyo")
        await self.window.choose("Add a city", "Tokyo")
        self.assertShows("Tokyo")
        await self.window.click("Delete city")
        self.assertNotShows("Tokyo")

    async def test_a_city_can_only_be_added_once(self):
        await self.window.choose("Add a city", "Tokyo")
        with self.assertRaises(AssertionError):  # it isn't in the list any more
            await self.window.choose("Add a city", "Tokyo")
        await self.window.click("Delete city")
        await self.window.choose("Add a city", "Tokyo")
        self.assertShows("Tokyo")

    async def test_a_redraw_while_choosing_a_city(self):
        """The clock can redraw after the list changes, but before the app hears of it."""
        await self.window.choose("Add a city", "Tokyo", delay=1.1)
        self.assertShows("Tokyo")

    async def test_cities_are_kept_while_another_page_is_shown(self):
        await self.window.choose("Add a city", "Tokyo")
        await self.window.choose("Add a city", "Paris")
        await self.window.click("Timer")
        self.assertNotShows("Paris")
        await self.window.click("Clock")
        self.assertShows("Tokyo")
        self.assertShows("Paris")


class StopwatchTests(AppTests):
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
        times = self.window.times()[1:]  # the first is the stopwatch itself
        self.assertEqual(len(times), 3)
        self.assertEqual(times, sorted(times, reverse=True))

    async def test_lap_does_nothing_until_started(self):
        await self.window.click("Lap")
        self.assertNotShows("Laps:")


class TimerTests(AppTests):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        await self.window.click("Timer")

    async def add_timer(self, duration):
        await self.window.type("Duration (seconds)", duration)
        await self.window.click("Add Timer")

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

    async def test_alarm_rings_when_a_timer_finishes(self):
        await self.add_timer("0.2")
        await self.window.click("Start")
        self.assertEqual(self.window.sounds_played, 0)
        await self.window.wait_for("The 00:00:00.2 timer has finished")
        self.assertEqual(self.window.sounds_played, 1)

    async def test_alarm_rings_while_another_page_is_shown(self):
        await self.add_timer("0.2")
        await self.window.click("Start")
        await self.window.click("Clock")
        await self.window.wait_for("The 00:00:00.2 timer has finished")
        self.assertEqual(self.window.sounds_played, 1)

    async def test_a_paused_or_deleted_timer_does_not_ring(self):
        await self.add_timer("0.2")
        await self.window.click("Start")
        await self.window.click("Pause")
        await self.add_timer("0.2")
        await self.window.click("Start")
        await self.window.click("Delete")
        await self.window.click("Delete")
        await asyncio.sleep(0.4)
        self.assertEqual(self.window.sounds_played, 0)

    async def test_stopwatch_keeps_going_when_a_timer_runs_out(self):
        await self.window.click("Stopwatch")
        await self.window.click("Start")
        await self.window.click("Timer")
        await self.add_timer("0.1")
        await self.window.click("Start")
        await self.window.wait_for("Time's up!")
        await self.window.click("Stopwatch")
        before = self.window.times()
        await asyncio.sleep(0.1)
        self.assertNotEqual(self.window.times(), before)
