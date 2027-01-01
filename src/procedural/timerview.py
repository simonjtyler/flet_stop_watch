"""The timer page, which can run several countdowns at once."""

from __future__ import annotations

import asyncio

import flet as ft
from alarm import Alarm
from helpers import REDRAW_SECONDS, format_time, match_time_format
from timekeeping import Countdown

# The usual padding leaves too little room for the words in these narrow buttons
NARROW = ft.ButtonStyle(padding=0)
NARROW_DELETE = ft.ButtonStyle(padding=0, color=ft.Colors.ERROR)  # a warning colour


class TimerCard(ft.Card):
    """Shows one countdown, with buttons to start, pause, reset and delete it."""

    def __init__(self, duration: float, view: TimerView, **kwargs):
        super().__init__(**kwargs)
        self.countdown = Countdown(duration)  # seconds
        self._view = view
        self._dp = 1

        self.display = ft.Text(size=24)
        self._show_remaining()
        self.start_pause_button = ft.FilledButton(
            "Start", on_click=self.start_pause, width=69, style=NARROW
        )
        self.reset_button = ft.FilledTonalButton(
            "Reset", on_click=self.reset, width=65, style=NARROW
        )
        self.delete_button = ft.OutlinedButton(
            "Delete", on_click=self.on_delete, width=65, style=NARROW_DELETE
        )
        self.content = ft.Container(
            ft.Row(
                [
                    self.display,
                    self.start_pause_button,
                    self.reset_button,
                    self.delete_button,
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=4,
            ),
            padding=ft.Padding.only(left=2),
        )
        self._redraw_task = None  # only while the countdown is running

    def __str__(self) -> str:
        return f"TimerCard({self.countdown.duration}, running={self.countdown.running})"

    def did_mount(self):
        """Flet calls this when the card is added to the page."""
        self.page.run_task(self.start_pause_button.focus)

    def will_unmount(self):
        """Stop redrawing. Flet calls this before the card is removed."""
        self._stop_redrawing()

    def start_pause(self, e: ft.ControlEvent):
        """Start, pause or resume the countdown."""
        if self.countdown.running:  # Pause timer
            self.countdown.pause()
            self._stop_redrawing()
            self._show_remaining()
            self.start_pause_button.content = "Resume"
        else:  # Start timer
            self.countdown.start()
            self.start_pause_button.content = "Pause"
            self._redraw_task = self.page.run_task(self._redraw)

    async def _redraw(self):
        """Keep the display up to date until time is up or this task is cancelled."""
        while not self.countdown.finished:
            if self._view.visible:
                self._show_remaining()
                self.display.update()
            await asyncio.sleep(REDRAW_SECONDS)  # other code runs in the meantime
        self.countdown.pause()
        self.display.value = "Time's up!"
        self.start_pause_button.content = "Start"
        self.start_pause_button.disabled = True  # until it is reset
        self.update()
        await self._view.alarm.ring(self.page, self.countdown.duration)

    def _stop_redrawing(self):
        """Cancel the redraw task, if there is one."""
        if self._redraw_task:
            self._redraw_task.cancel()
            self._redraw_task = None

    def _show_remaining(self):
        """Put the remaining time in the display, ready for the next update."""
        self.display.value = format_time(
            self.countdown.remaining, decimal_places=self._dp
        )

    def reset(self, e):
        """Stop, and go back to the full duration."""
        self.countdown.reset()
        self._stop_redrawing()
        self._show_remaining()
        self.start_pause_button.content = "Start"
        self.start_pause_button.disabled = False

    def on_delete(self, e):
        """Handle deletion of this timer card."""
        self._view.delete_timer(self)


class TimerView(ft.Container):
    """Shows a box for adding countdowns, and a card for each one."""

    def __init__(self, alarm: Alarm, **kwargs):
        super().__init__(**kwargs)
        self.expand = True
        self.alarm = alarm  # the timer cards ring it
        self.timers = ft.Column([], expand=True, scroll=ft.ScrollMode.AUTO)
        self.duration_input = ft.TextField(
            label="Duration (seconds)",
            expand=True,
            on_change=self.slash_to_colon,
            on_submit=self.add_timer,
            value="",
            keyboard_type=ft.KeyboardType.DATETIME,  # on Android, numbers and a colon
        )
        self.add_button = ft.FilledButton("Add Timer", on_click=self.add_timer)
        self.content = ft.Column(
            [
                # ft.Text("Timers", size=24),
                ft.Row([self.duration_input, self.add_button]),
                self.timers,
            ],
            alignment=ft.MainAxisAlignment.START,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            expand=True,
        )

    def __str__(self) -> str:
        return f"TimerView: timers={self.timers.controls}"

    def will_unmount(self):
        """Stop all the redrawing. Flet calls this before the view is removed."""
        for timer in self.timers.controls:
            timer.will_unmount()

    def slash_to_colon(self, e):
        """Change "/" to ":", as Android's "/ :" key types "/" unless it is held down."""
        self.duration_input.value = self.duration_input.value.replace("/", ":")

    async def add_timer(self, e):
        """Add a countdown for the duration typed in, or show an error."""
        value = self.duration_input.value.strip()  # type: ignore
        seconds = match_time_format(value)
        if seconds is None or seconds <= 0:
            self.duration_input.error = "Expecting positive s, m:s, or h:m:s"
            await self.duration_input.focus()
            return
        self.duration_input.error = None
        self.timers.controls.append(TimerCard(duration=seconds, view=self))
        self.duration_input.value = ""

    def delete_timer(self, timer):
        """Remove a card from the page."""
        if timer in self.timers.controls:
            self.timers.controls.remove(timer)
