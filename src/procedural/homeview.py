"""The clock page."""

import asyncio
import datetime

import flet as ft


class HomeView(ft.Container):
    """Shows the current time."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.expand = True
        self.time_text = ft.Text(value="", size=32)
        self.content = ft.Column(
            [ft.Text("Current Time", size=24), self.time_text],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def did_mount(self):
        """Start the clock. Flet calls this when the view is added to the page."""
        self._redraw_task = self.page.run_task(self._redraw)

    def will_unmount(self):
        """Stop the clock. Flet calls this before the view is removed."""
        self._redraw_task.cancel()

    async def _redraw(self):
        """Show the time at the start of every second."""
        while True:
            now = datetime.datetime.now()
            self.time_text.value = now.strftime("%H:%M:%S")
            self.time_text.update()
            # Sleep for what is left of this second. Other code runs in the meantime.
            await asyncio.sleep(1 - now.microsecond / 1_000_000)
