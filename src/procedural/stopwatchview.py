"""The stopwatch page, with its list of laps."""

import asyncio

import flet as ft
from helpers import REDRAW_SECONDS, format_time
from timekeeping import Stopwatch


class LapCard(ft.Card):
    """Shows one lap time, with a button to delete it."""

    def __init__(self, lap_time, on_delete, **kwargs):
        super().__init__(**kwargs)
        self.lap_time = lap_time
        self.on_delete = on_delete
        self.content = ft.Container(
            content=ft.Row(
                [
                    ft.Text(lap_time, size=20),
                    ft.IconButton(
                        ft.Icons.DELETE, on_click=self.delete, tooltip="Delete lap"
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            padding=ft.Padding.symmetric(vertical=2, horizontal=6),
        )

    def delete(self, e):
        """Ask the stopwatch page to remove this card."""
        self.on_delete(self)


class StopwatchView(ft.Container):
    """Shows a stopwatch, its buttons and the recorded laps."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.expand = True

        self.stopwatch = Stopwatch()
        self.elapsed_time_display = ft.Text(value=format_time(0), size=32)
        self.laps_heading = ft.Text("Laps:", size=24, visible=False)
        self.laps_display = ft.Column(
            [],
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=4,
        )
        self.start_stop_button = ft.FilledButton("Start", on_click=self.start_stop)
        self.lap_button = ft.FilledTonalButton(
            "Lap", on_click=self.record_lap, disabled=True
        )
        self.reset_button = ft.FilledTonalButton(
            "Reset", on_click=self.reset, disabled=True
        )
        self.content = ft.Column(
            [
                self.elapsed_time_display,
                ft.Row(
                    [self.start_stop_button, self.lap_button, self.reset_button],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                self.laps_heading,
                self.laps_display,
            ],
            alignment=ft.MainAxisAlignment.START,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            expand=True,
        )
        self._redraw_task = None  # only while the stopwatch is running

    def __str__(self) -> str:
        return f"StopwatchView id={id(self)}, {self.stopwatch.elapsed=}, {self.stopwatch.running=}, {self.visible=}"

    def will_unmount(self):
        """Stop redrawing. Flet calls this before the view is removed."""
        self._stop_redrawing()

    async def _redraw(self):
        """Keep the display up to date until this task is cancelled."""
        while True:
            if self.visible:
                self._show_elapsed()
                self.elapsed_time_display.update()
            await asyncio.sleep(REDRAW_SECONDS)  # other code runs in the meantime

    def _stop_redrawing(self):
        """Cancel the redraw task, if there is one."""
        if self._redraw_task:
            self._redraw_task.cancel()
            self._redraw_task = None

    def _show_elapsed(self):
        """Put the elapsed time in the display, ready for the next update."""
        self.elapsed_time_display.value = format_time(self.stopwatch.elapsed)

    def start_stop(self, e: ft.ControlEvent):
        """Start or stop the stopwatch, and enable the buttons that now make sense."""
        if not self.stopwatch.running:  # START
            self.stopwatch.start()
            self._redraw_task = self.page.run_task(self._redraw)
            self.lap_button.disabled = False
            self.reset_button.disabled = True
            self.start_stop_button.content = "Stop"
        else:  # STOP
            self.stopwatch.stop()
            self._stop_redrawing()
            self._show_elapsed()
            self.start_stop_button.disabled = False
            self.lap_button.disabled = True
            self.reset_button.disabled = False
            self.start_stop_button.content = "Start"

    def record_lap(self, e: ft.ControlEvent):
        """Add the current time to the top of the list, so the newest lap is in view."""
        lap_time = format_time(self.stopwatch.elapsed)
        lap_card = LapCard(lap_time, self.delete_lap)
        self.laps_display.controls.insert(0, lap_card)
        self.laps_heading.visible = True

    def delete_lap(self, lap_card):
        """Remove a lap, and the heading too if it was the last one."""
        if lap_card in self.laps_display.controls:
            self.laps_display.controls.remove(lap_card)
            if not self.laps_display.controls:
                self.laps_heading.visible = False

    def reset(self, e: ft.ControlEvent):
        """Go back to zero and clear the laps."""
        self.stopwatch.reset()
        self._show_elapsed()
        self.laps_display.controls.clear()
        self.laps_heading.visible = False
        self.start_stop_button.disabled = False
        self.lap_button.disabled = True
        self.reset_button.disabled = True
