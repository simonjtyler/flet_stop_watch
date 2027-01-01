"""The clock page."""

import flet as ft
import datetime


class HomeView(ft.Container):
    """Shows the current time."""

    def __init__(self, page: ft.Page, timer, **kwargs):
        super().__init__(**kwargs)
        self.page = page
        self.timer = timer
        self.expand = True
        self.time_text = ft.Text(value="", size=32)
        self.content = ft.Column(
            [ft.Text("Current Time", size=24), self.time_text],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
        self._subscribed = False

    def __str__(self) -> str:
        return f"HomeView id={id(self)}, {self.visible=}"

    def did_mount(self):
        """Start the updates. Flet calls this when the view is added to the page."""
        if not self._subscribed:
            self.timer.subscribe(self.update_time)
            self._subscribed = True
        self.update_time()

    def update_time(self):
        """Redraw the time, but only when the seconds have changed."""
        now = datetime.datetime.now().strftime("%H:%M:%S")
        if self.visible and now != self.time_text.value:
            self.time_text.value = now
            self.time_text.update()

    def will_unmount(self):
        """Stop the updates. Flet calls this before the view is removed."""
        if self._subscribed:
            self.timer.unsubscribe(self.update_time)
            self._subscribed = False
