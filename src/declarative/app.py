"""Puts the three pages together, in the declarative style."""

import asyncio

import flet as ft
from alarm import Alarm
from declarative.homeview import HomePage
from declarative.stopwatchview import StopwatchPage, StopwatchState
from declarative.timerview import TimerPage, TimersState
from window import set_up_window


def toggle_light_dark():
    """Switch between light and dark mode."""
    page = ft.context.page
    if page.theme_mode == ft.ThemeMode.SYSTEM:  # still matching the device
        is_dark = page.platform_brightness == ft.Brightness.DARK
    else:
        is_dark = page.theme_mode == ft.ThemeMode.DARK
    page.theme_mode = ft.ThemeMode.LIGHT if is_dark else ft.ThemeMode.DARK
    page.update()  # the mode belongs to the page, not to a component


def tab(label, icon):
    """Describe one button on the navigation bar."""
    return ft.NavigationBarDestination(
        label=label, icon=icon, selected_icon=ft.Icon(icon, color=ft.Colors.PRIMARY)
    )


@ft.component
def App(alarm: Alarm):
    """The whole app: the two bars, and whichever page is chosen.

    Only the chosen page exists. The cities, stopwatch and timers are kept here, and not in
    their pages, so that they are still there after another page has been on the screen.
    """
    page_number, set_page_number = ft.use_state(0)
    cities, set_cities = ft.use_state([])
    stopwatch, _ = ft.use_state(StopwatchState)
    timers, _ = ft.use_state(TimersState)
    page = ft.context.page

    async def watch_timers():
        """Ring the alarm when a timer finishes, whichever page is on the screen."""
        while page.data == "open":
            for timer in list(timers.timers):  # a copy, as one may be deleted meanwhile
                if timer.running and timer.countdown.finished:
                    timer.finish()
                    await alarm.ring(page, timer.countdown.duration)
            await asyncio.sleep(0.1)  # other code runs in the meantime

    ft.use_effect(watch_timers, [])  # starts with the app

    if page_number == 0:
        title, chosen_page = "Clock", HomePage(cities, set_cities)
    elif page_number == 1:
        title, chosen_page = "Stopwatch", StopwatchPage(stopwatch)
    else:
        title, chosen_page = "Timer", TimerPage(timers)

    return ft.View(
        appbar=ft.AppBar(
            title=ft.Text(title),
            actions=[
                ft.IconButton(
                    ft.Icons.WB_SUNNY_OUTLINED,
                    tooltip="Light or dark mode",
                    on_click=toggle_light_dark,
                ),
            ],
        ),
        navigation_bar=ft.NavigationBar(
            destinations=[
                tab("Clock", ft.Icons.ACCESS_TIME),
                tab("Stopwatch", ft.Icons.TIMER_OUTLINED),
                tab("Timer", ft.Icons.TIMELAPSE),
            ],
            selected_index=page_number,
            on_change=lambda e: set_page_number(e.control.selected_index),
        ),
        controls=[ft.Container(chosen_page, expand=True)],
    )


def handle_close(e: ft.Event[ft.Page]):
    """Tell the redrawing loops to end. Flet calls this once the window has gone.

    Flet cancels a loop when its component leaves the page, but not when the window closes.
    """
    e.page.data = "closed"


def main(page: ft.Page):
    """Put the app in the window. Flet calls this when the app starts."""
    set_up_window(page)
    page.data = "open"  # Flet leaves data for us to use. The redrawing loops check it
    page.on_close = handle_close
    page.render_views(App, Alarm())
