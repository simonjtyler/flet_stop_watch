"""Starts the app and puts the three pages together."""

import flet as ft
from homeview import HomeView
from stopwatchview import StopwatchView
from timerview import TimerView
from apptimer import AppTimer
import logging


class StopWatch_App(ft.Container):
    """Holds the three pages, the navigation bar and the app bar.

    All three pages always exist. Changing page shows one and hides the others, so a
    stopwatch or countdown keeps running while another page is on the screen.
    """

    def __init__(self, page: ft.Page, timer, **kwargs):
        super().__init__(**kwargs)
        self.page: ft.Page = page
        self.height = 600  # need constraint for scroll bars in other pages
        self.padding = ft.padding.only(bottom=60)  # Adjusted to match navbar height
        self.timer = timer

        # Each view needs to be defined here, put in the app_views list,
        # and, if accessed from the navbar, set reference put in the data dict
        self.home_view = HomeView(page, timer, visible=True)
        self.stopwatch_view = StopwatchView(page, timer, visible=False)
        self.timer_view = TimerView(page, timer, visible=False)
        self.app_views = [self.home_view, self.stopwatch_view, self.timer_view]
        self.content = ft.Row(self.app_views, width=page.window.width)

        self.page.navigation_bar = ft.NavigationBar(
            destinations=[
                ft.NavigationBarDestination(
                    icon=ft.Icons.ACCESS_TIME,
                    selected_icon=ft.Icon(ft.Icons.ACCESS_TIME, color=ft.Colors.BLUE),
                    label="Clock",
                    data={"view": self.home_view},
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.TIMER_OUTLINED,
                    selected_icon=ft.Icon(
                        ft.Icons.TIMER_OUTLINED, color=ft.Colors.BLUE
                    ),
                    label="Stopwatch",
                    data={"view": self.stopwatch_view},
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.TIMELAPSE,
                    selected_icon=ft.Icon(ft.Icons.TIMELAPSE, color=ft.Colors.BLUE),
                    label="Timer",
                    data={"view": self.timer_view},
                ),
            ],
            on_change=self.handle_navbar,
        )
        self._set_app_bar()

    def _set_app_bar(self):
        """Create the bar at the top, with its button for light or dark mode."""
        # Set up the page theme based on platform brightness so the toggle works correctly
        if self.page.theme_mode == ft.ThemeMode.LIGHT:
            self.page.theme_mode = ft.ThemeMode.DARK
        else:
            self.page.theme_mode = ft.ThemeMode.LIGHT

        self.page.appbar = ft.AppBar(
            title=ft.Text("World Clock"),
            actions=[
                ft.IconButton(
                    ft.Icons.WB_SUNNY_OUTLINED,
                    on_click=self.toggle_light_dark,  # type: ignore
                ),
            ],
        )

    def toggle_light_dark(self, e: ft.TapEvent):
        """Switch between light and dark mode."""
        if self.page.theme_mode == ft.ThemeMode.LIGHT:
            self.page.theme_mode = ft.ThemeMode.DARK
        else:
            self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.update()

    def handle_navbar(self, e: ft.ControlEvent):
        """Handle the navigation bar selection and update the visible view."""
        try:
            selected_index = int(e.control.selected_index)
            selected_view = e.control.destinations[selected_index].data["view"]
            for view in self.app_views:
                view.visible = view == selected_view
            title = e.control.destinations[selected_index].label
            self.page.appbar.title.value = title  # type: ignore
            self.page.update()
        except (ValueError, TypeError, TypeError) as error:
            logging.error(f"Error handling navbar selection, {e.control=}, {error=}")
            return


def main(page: ft.Page):
    """Set up the window. Flet calls this when the app starts."""
    page.title = "Stop Watch - Demo"
    page.window.width = 500
    page.window.max_width = 1000
    page.window.min_width = 370
    page.window.icon = "icon.ico"  # in the assets folder

    timer = AppTimer(interval_ms=33)  # about 30 redraws a second looks smooth
    timer.start()

    def on_app_close(e):
        timer.stop()

    page.on_close = on_app_close
    page.add(StopWatch_App(page, timer))


ft.app(target=main, view=ft.AppView.FLET_APP)
