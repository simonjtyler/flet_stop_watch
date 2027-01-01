"""Starts the app and puts the three pages together."""

import flet as ft
from homeview import HomeView
from stopwatchview import StopwatchView
from timerview import TimerView
import logging


class StopWatch_App(ft.Container):
    """Holds the three pages, the navigation bar and the app bar.

    All three pages always exist. Changing page shows one and hides the others, so a
    stopwatch or countdown keeps running while another page is on the screen.
    """

    def __init__(self, page: ft.Page, **kwargs):
        super().__init__(**kwargs)
        self.height = 600  # need constraint for scroll bars in other pages
        self.padding = ft.Padding.only(bottom=60)  # Adjusted to match navbar height

        # Each view needs to be defined here, put in the app_views list,
        # and, if accessed from the navbar, set reference put in the data dict
        self.home_view = HomeView(visible=True)
        self.stopwatch_view = StopwatchView(visible=False)
        self.timer_view = TimerView(visible=False)
        self.app_views = [self.home_view, self.stopwatch_view, self.timer_view]
        self.content = ft.Row(self.app_views, width=page.window.width)

        page.navigation_bar = ft.NavigationBar(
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
        self._set_app_bar(page)

    def _set_app_bar(self, page: ft.Page):
        """Create the bar at the top, with its button for light or dark mode."""
        # Set up the page theme based on platform brightness so the toggle works correctly
        if page.theme_mode == ft.ThemeMode.LIGHT:
            page.theme_mode = ft.ThemeMode.DARK
        else:
            page.theme_mode = ft.ThemeMode.LIGHT

        page.appbar = ft.AppBar(
            title=ft.Text("World Clock"),
            actions=[
                ft.IconButton(
                    ft.Icons.WB_SUNNY_OUTLINED,
                    tooltip="Light or dark mode",
                    on_click=self.toggle_light_dark,
                ),
            ],
        )

    def toggle_light_dark(self, e: ft.Event[ft.IconButton]):
        """Switch between light and dark mode."""
        if self.page.theme_mode == ft.ThemeMode.LIGHT:
            self.page.theme_mode = ft.ThemeMode.DARK
        else:
            self.page.theme_mode = ft.ThemeMode.LIGHT

    def handle_navbar(self, e: ft.Event[ft.NavigationBar]):
        """Handle the navigation bar selection and update the visible view."""
        try:
            selected_index = int(e.control.selected_index)
            selected_view = e.control.destinations[selected_index].data["view"]
            for view in self.app_views:
                view.visible = view is selected_view
            title = e.control.destinations[selected_index].label
            self.page.appbar.title.value = title  # type: ignore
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

    page.add(StopWatch_App(page))


if __name__ == "__main__":
    ft.run(main)
