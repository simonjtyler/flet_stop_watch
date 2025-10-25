from __future__ import annotations
import flet as ft
from apptimer import AppTimer
from helpers import format_time, match_time_format


class TimerCard(ft.Card):
    ""

    def __init__(
        self,
        duration: float,
        timer: AppTimer,
        *,
        running: bool = False,
        remaining: float | None = None,
        view: TimerView | None = None,
        page: ft.Page | None = None,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.duration = duration  # seconds
        self.remaining = remaining if remaining and remaining > 0 else duration
        self.running = running
        self.timer = timer
        self._view = view
        self.page = page
        self._dp = 1

        self.display = ft.Text(
            value=format_time(self.remaining, decimal_places=self._dp), size=24
        )
        self.start_pause_button = ft.ElevatedButton(
            "Start", on_click=self.start_pause, width=69
        )
        self.reset_button = ft.ElevatedButton("Reset", on_click=self.reset, width=65)
        self.delete_button = ft.ElevatedButton(
            "Delete", on_click=self.on_delete, width=65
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
            ),
            padding=ft.padding.only(left=2),
        )
        self._last_update = self.timer.time()
        self._subscribed = False

    def __str__(self) -> str:
        return f"TimerCard({self.duration}, running={self.running}, visible={self.visible})"

    @property
    def visible(self):
        return self.parent.visible if self.parent else False

    @visible.setter
    def visible(self, value: bool | None):
        pass  # Read-only, controlled by parent

    def did_mount(self):
        self.start_pause_button.focus()
        if self.running:
            self.running = False  # it will be switched back!
            self.start_pause(None)
        self.update()

    def start_pause(self, e: ft.ControlEvent | None):
        if self.running:  # Pause timer
            self.running = False
            self.start_pause_button.text = "Resume"
            self.update()
            self.unsubscribe_timer()
        else:  # Start timer
            self.running = True
            self.start_pause_button.text = "Pause"
            self._last_update = self.timer.time()
            if not self._subscribed:
                self.timer.subscribe(self.update_timer)
                self._subscribed = True
            self.update()

    def update_timer(self):
        if self.running and self.remaining > 0:
            now = self.timer.time()
            elapsed = now - self._last_update
            self.remaining -= elapsed
            self._last_update = now
            self.display.value = format_time(self.remaining, decimal_places=self._dp)
            self.update()
            if self.remaining <= 0:
                self.display.value = "Time's up!"
                self.running = False
                self.start_pause_button.disabled = True
                self.update()
                self.unsubscribe_timer()

    def reset(self, e):
        self.running = False
        self.remaining = self.duration
        self.display.value = format_time(self.remaining, decimal_places=self._dp)
        self.start_pause_button.text = "Start"
        self.start_pause_button.disabled = False
        self.update()
        self.unsubscribe_timer()

    def on_delete(self, e):
        """Handle deletion of this timer card."""
        self.unsubscribe_timer()
        if type(self._view) is TimerView:
            self._view.delete_timer(self)
        else:  # Not running inside a TimerView
            try:
                assert self.page is not None and self.page.controls is not None
                self.page.controls.remove(self)
                self.page.update()
            except ValueError as e:
                raise e

    def unsubscribe_timer(self):
        if self._subscribed:
            self.timer.unsubscribe(self.update_timer)
            self._subscribed = False


class TimerView(ft.Container):
    def __init__(self, page: ft.Page, timer, **kwargs):
        super().__init__(**kwargs)
        self.page = page
        self.expand = True
        self.timer = timer
        self.timers = ft.Column([], alignment=ft.MainAxisAlignment.START)
        self.duration_input = ft.TextField(
            label="Duration (seconds)", expand=True, on_submit=self.add_timer, value=""
        )
        self.add_button = ft.ElevatedButton("Add Timer", on_click=self.add_timer)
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

    def add_timer(self, e):
        value = self.duration_input.value.strip()  # type: ignore
        seconds = match_time_format(value)
        if seconds is None or seconds <= 0:
            self.duration_input.error_text = "Expecting positive s, m:s, or h:m:s"
            self.duration_input.focus()
            self.duration_input.update()
            return
        self.duration_input.error_text = None
        timer = TimerCard(duration=seconds, timer=self.timer, view=self)  # type: ignore
        self.timers.controls.append(timer)
        self.duration_input.value = ""
        self.update()

    def delete_timer(self, timer):
        if timer in self.timers.controls:
            self.timers.controls.remove(timer)
            self.update()

    def will_unmount(self):
        for timer in self.timers.controls:
            if type(timer) is TimerCard:
                timer.unsubscribe_timer()


if __name__ == "__main__":
    # Test some timecards
    from apptimer import AppTimer

    def main(page: ft.Page):
        page.window.width = 400
        timer = AppTimer()
        timer.start()
        page.add(
            TimerCard(60, timer, page=page),
            TimerCard(60 * 5, timer, page=page),
            TimerCard(123, timer, page=page, running=True),
        )

    ft.app(target=main)
