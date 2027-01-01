"""The stopwatch page, with its laps."""

import asyncio
from dataclasses import dataclass, field

import flet as ft
from helpers import REDRAW_SECONDS, format_time
from timekeeping import Stopwatch


@ft.observable
@dataclass
class StopwatchState:
    """The data for this page. Flet redraws the page when running or laps changes."""

    stopwatch: Stopwatch = field(default_factory=Stopwatch)
    running: bool = False
    laps: list[str] = field(default_factory=list)

    def start_stop(self):
        """Start or stop the stopwatch."""
        if self.running:
            self.stopwatch.stop()
        else:
            self.stopwatch.start()
        self.running = self.stopwatch.running

    def record_lap(self):
        """Add the current time to the top of the list, so the newest lap is in view."""
        self.laps.insert(0, format_time(self.stopwatch.elapsed))

    def reset(self):
        """Go back to zero and clear the laps."""
        self.stopwatch.reset()
        self.laps.clear()


@ft.component
def ElapsedTime(stopwatch, running):
    """The time. It is a component of its own so that only this is redrawn so often."""
    page = ft.context.page
    _, set_redraws = ft.use_state(0)

    async def redraw():
        while running and page.data == "open":
            set_redraws(lambda redraws: redraws + 1)  # a change makes Flet redraw this
            await asyncio.sleep(REDRAW_SECONDS)  # other code runs in the meantime

    ft.use_effect(redraw, [running])  # runs again each time running changes

    return ft.Text(format_time(stopwatch.elapsed), size=32)


@ft.memo  # skips a card whose lap has not changed, which matters with many laps
@ft.component
def LapCard(lap_time, on_delete):
    """Shows one lap time, with a button to delete it."""
    return ft.Card(
        ft.Container(
            ft.Row(
                [
                    ft.Text(lap_time, size=20),
                    ft.IconButton(
                        ft.Icons.DELETE,
                        on_click=lambda: on_delete(lap_time),
                        tooltip="Delete lap",
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            padding=ft.Padding.symmetric(vertical=2, horizontal=6),
        )
    )


@ft.component
def StopwatchPage(state: StopwatchState):
    """Shows the stopwatch, its buttons and the recorded laps."""
    running = state.running
    used = state.stopwatch.elapsed > 0

    return ft.Column(
        [
            ElapsedTime(state.stopwatch, running),
            ft.Row(
                [
                    ft.FilledButton(
                        "Stop" if running else "Start", on_click=state.start_stop
                    ),
                    ft.FilledTonalButton(
                        "Lap", on_click=state.record_lap, disabled=not running
                    ),
                    ft.FilledTonalButton(
                        "Reset", on_click=state.reset, disabled=running or not used
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            ft.Text("Laps:", size=24, visible=len(state.laps) > 0),
            ft.Column(
                [LapCard(lap, on_delete=state.laps.remove) for lap in state.laps],
                expand=True,
                scroll=ft.ScrollMode.AUTO,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=4,
            ),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        expand=True,
    )
