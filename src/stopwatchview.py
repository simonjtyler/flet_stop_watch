"""The stopwatch page, with its list of laps."""

import flet as ft
from helpers import format_time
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
            padding=ft.padding.symmetric(vertical=2, horizontal=6),
        )

    def delete(self, e):
        """Ask the stopwatch page to remove this card."""
        self.on_delete(self)


class StopwatchView(ft.Container):
    """Shows a stopwatch, its buttons and the recorded laps."""

    def __init__(self, page: ft.Page, timer, **kwargs):
        super().__init__(**kwargs)
        self.page = page
        self.timer = timer
        self.expand = True

        self.stopwatch = Stopwatch()
        self.elapsed_time_display = ft.Text(value=format_time(0), size=32)
        self.laps_heading = ft.Text("Laps:", size=24, visible=False)
        self.laps_display = ft.Column(
            [],
            expand=True,
            height=400,
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=4,
        )
        self.start_stop_button = ft.ElevatedButton("Start", on_click=self.start_stop)
        self.lap_button = ft.ElevatedButton(
            "Lap", on_click=self.record_lap, disabled=True
        )
        self.reset_button = ft.ElevatedButton(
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
        self._subscribed = False

    def __str__(self) -> str:
        return f"StopwatchView id={id(self)}, {self.stopwatch.elapsed=}, {self.stopwatch.running=}, {self.visible=}"

    def did_mount(self):
        """Start the updates. Flet calls this when the view is added to the page."""
        if not self._subscribed:
            self.timer.subscribe(self._timer_tick)
            self._subscribed = True
        self.update()

    def _timer_tick(self):
        """Redraw the time. AppTimer calls this about 30 times a second."""
        if self.stopwatch.running and self.visible:
            self._show_elapsed()
            self.elapsed_time_display.update()

    def _show_elapsed(self):
        """Put the elapsed time in the display, ready for the next update."""
        self.elapsed_time_display.value = format_time(self.stopwatch.elapsed)

    def start_stop(self, e: ft.ControlEvent):
        """Start or stop the stopwatch, and enable the buttons that now make sense."""
        if not self.stopwatch.running:  # START
            self.stopwatch.start()
            self.lap_button.disabled = False
            self.reset_button.disabled = True
            self.start_stop_button.text = "Stop"
        else:  # STOP
            self.stopwatch.stop()
            self._show_elapsed()
            self.start_stop_button.disabled = False
            self.lap_button.disabled = True
            self.reset_button.disabled = False
            self.start_stop_button.text = "Start"
        self.update()

    def record_lap(self, e: ft.ControlEvent):
        """Add the current time to the list of laps."""
        lap_time = format_time(self.stopwatch.elapsed)
        lap_card = LapCard(lap_time, self.delete_lap)
        self.laps_display.controls.append(lap_card)
        self.laps_heading.visible = True
        self.update()

    def delete_lap(self, lap_card):
        """Remove a lap, and the heading too if it was the last one."""
        if lap_card in self.laps_display.controls:
            self.laps_display.controls.remove(lap_card)
            if not self.laps_display.controls:
                self.laps_heading.visible = False
            self.update()

    def reset(self, e: ft.ControlEvent):
        """Go back to zero and clear the laps."""
        self.stopwatch.reset()
        self._show_elapsed()
        self.laps_display.controls.clear()
        self.laps_heading.visible = False
        self.start_stop_button.disabled = False
        self.lap_button.disabled = True
        self.reset_button.disabled = True
        self.update()

    def will_unmount(self):
        """Stop the updates. Flet calls this before the view is removed."""
        if self._subscribed:
            self.timer.unsubscribe(self._timer_tick)
            self._subscribed = False
        self.stopwatch.stop()
