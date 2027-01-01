"""The timer page, which can run several countdowns at once."""

import asyncio
from dataclasses import dataclass, field

import flet as ft
from helpers import REDRAW_SECONDS, format_time, match_time_format
from timekeeping import Countdown

# The usual padding leaves too little room for the words in these narrow buttons
NARROW = ft.ButtonStyle(padding=0)
NARROW_DELETE = ft.ButtonStyle(padding=0, color=ft.Colors.ERROR)  # a warning colour


@ft.observable
@dataclass(eq=False)  # two timers of the same length are still different timers
class TimerState:
    """The data for one timer. Flet redraws its card when running or finished changes."""

    countdown: Countdown
    running: bool = False
    finished: bool = False

    def start_pause(self):
        """Start, pause or resume the countdown."""
        if self.running:
            self.countdown.pause()
        else:
            self.countdown.start()
        self.running = self.countdown.running

    def finish(self):
        """Time is up."""
        self.countdown.pause()
        self.running = False
        self.finished = True

    def reset(self):
        """Stop, and go back to the full duration."""
        self.countdown.reset()
        self.running = False
        self.finished = False


@ft.observable
@dataclass
class TimersState:
    """The data for this page. Flet redraws the page when a timer is added or deleted."""

    timers: list[TimerState] = field(default_factory=list)


@ft.component
def RemainingTime(timer: TimerState):
    """The time left. It is a component of its own so that only this is redrawn so often."""
    page = ft.context.page
    _, set_redraws = ft.use_state(0)

    async def redraw():
        while timer.running and page.data == "open":
            if timer.countdown.finished:
                timer.finish()
            set_redraws(lambda redraws: redraws + 1)  # a change makes Flet redraw this
            await asyncio.sleep(REDRAW_SECONDS)  # other code runs in the meantime

    ft.use_effect(redraw, [timer.running])  # runs again each time running changes

    time_left = format_time(timer.countdown.remaining, decimal_places=1)
    return ft.Text("Time's up!" if timer.finished else time_left, size=24)


@ft.component
def TimerCard(timer: TimerState, on_delete):
    """Shows one countdown, with buttons to start, pause, reset and delete it."""
    start_button = ft.use_ref()

    async def focus_start_button():
        await start_button.current.focus()

    ft.on_mounted(focus_start_button)

    if timer.running:
        start_words = "Pause"
    elif 0 < timer.countdown.remaining < timer.countdown.duration:
        start_words = "Resume"
    else:
        start_words = "Start"

    return ft.Card(
        ft.Container(
            ft.Row(
                [
                    RemainingTime(timer),
                    ft.FilledButton(
                        start_words,
                        on_click=timer.start_pause,
                        disabled=timer.finished,
                        width=69,
                        style=NARROW,
                        ref=start_button,
                    ),
                    ft.FilledTonalButton(
                        "Reset", on_click=timer.reset, width=65, style=NARROW
                    ),
                    ft.OutlinedButton(
                        "Delete",
                        on_click=lambda: on_delete(timer),
                        width=65,
                        style=NARROW_DELETE,
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=4,
            ),
            padding=ft.Padding.only(left=2),
        )
    )


@ft.component
def TimerPage(state: TimersState):
    """Shows a box for adding countdowns, and a card for each one."""
    duration, set_duration = ft.use_state("")
    error, set_error = ft.use_state(None)
    duration_box = ft.use_ref()

    def handle_typing(e):
        """Change "/" to ":", as Android's "/ :" key types "/" unless it is held down."""
        set_duration(e.data.replace("/", ":"))

    async def add_timer():
        """Add a countdown for the duration typed in, or show an error."""
        seconds = match_time_format(duration.strip())
        if seconds is None or seconds <= 0:
            set_error("Expecting positive s, m:s, or h:m:s")
            await duration_box.current.focus()
            return
        state.timers.append(TimerState(Countdown(seconds)))
        set_duration("")
        set_error(None)

    return ft.Column(
        [
            ft.Row(
                [
                    ft.TextField(
                        label="Duration (seconds)",
                        value=duration,
                        error=error,
                        on_change=handle_typing,
                        on_submit=add_timer,
                        expand=True,
                        keyboard_type=ft.KeyboardType.DATETIME,  # numbers and a colon
                        ref=duration_box,
                    ),
                    ft.FilledButton("Add Timer", on_click=add_timer),
                ]
            ),
            ft.Column(
                [
                    TimerCard(
                        timer,
                        on_delete=state.timers.remove,
                        key=id(timer),  # tells Flet which card is which after a delete
                    )
                    for timer in state.timers
                ],
                expand=True,
                scroll=ft.ScrollMode.AUTO,
            ),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        expand=True,
    )
