import flet as ft


class StopWatch_App(ft.Container):
    def __init__(self, page: ft.Page):
        super().__init__()
        ## Initialize the GUI ##
        self.page: ft.Page = page

        # Each view needs to be defined here, put in the app_views list,
        # and, if accessed from the navbar, set reference put in the data dict
        self.home_view = ft.Column(
            [ft.Text("World Clock"), ft.Icon(ft.Icons.HOME)], visible=True
        )
        self.stopwatch_view = ft.Column(
            [ft.Text("Stop Watch!"), ft.Icon(ft.Icons.ACCESS_TIME)], visible=False
        )
        self.timer_view = ft.Column(
            [ft.Text("Timer!"), ft.Icon(ft.Icons.TIMER)], visible=False
        )
        self.app_views = [self.home_view, self.stopwatch_view, self.timer_view]
        self.page.add(ft.Row(self.app_views, width=page.window.width))

        self.page.navigation_bar = ft.NavigationBar(
            destinations=[
                ft.NavigationBarDestination(
                    icon=ft.Icons.ACCESS_TIME,
                    selected_icon=ft.Icons.ACCESS_TIME_FILLED,
                    label="World Clock",
                    data={"view": self.home_view},
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.TIMER_OUTLINED,
                    selected_icon=ft.Icons.TIMER,
                    label="Stopwatch",
                    data={"view": self.stopwatch_view},
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.TIMELAPSE_OUTLINED,
                    selected_icon=ft.Icons.TIMELAPSE,
                    label="Timer",
                    data={"view": self.timer_view},
                ),
            ],
            on_change=self.handle_navbar,
        )
        self._set_app_bar()

    def _set_app_bar(self):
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
            print(f"Error handling navbar selection, {e.control=}, {error=}")
            return


def main(page: ft.Page):
    page.title = "Stop Watch - Demo"
    page.window.width = 500
    # page.window.icon = "assets/icon.png"

    page.add(StopWatch_App(page))


ft.app(target=main, view=ft.AppView.FLET_APP)
