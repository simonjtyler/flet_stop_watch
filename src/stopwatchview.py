import flet as ft
from helpers import format_time


class LapCard(ft.Card):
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
        self.on_delete(self)


class StopwatchView(ft.Container):
    def __init__(self, page: ft.Page, timer, **kwargs):
        super().__init__(**kwargs)
        self.page = page
        self.timer = timer
        self.expand = True

        self.elapsed = 0.0
        self.running = False
        self.elapsed_time_display = ft.Text(value="00:00:00.000", size=32)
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
        self._last_update = timer.time()

    def __str__(self) -> str:
        return f"StopwatchView id={id(self)}, {self.elapsed=}, {self.running=}, {self.visible=}"

    def did_mount(self):
        if not self._subscribed:
            self.timer.subscribe(self._timer_tick)
            self._subscribed = True
        self.update()

    def _timer_tick(self):
        if self.running:
            now = self.timer.time()
            self.elapsed = now - self._last_update + self.elapsed
            self._last_update = now
            self.elapsed_time_display.value = format_time(self.elapsed)
            self.elapsed_time_display.update()

    def start_stop(self, e: ft.ControlEvent):
        if not self.running:  # START
            self.running = True
            self._last_update = self.timer.time()
            self.lap_button.disabled = False
            self.reset_button.disabled = True
            self.start_stop_button.text = "Stop"
        else:  # STOP
            self.running = False
            self.start_stop_button.disabled = False
            self.lap_button.disabled = True
            self.reset_button.disabled = False
            self.start_stop_button.text = "Start"
        self.update()

    def record_lap(self, e: ft.ControlEvent):
        lap_time = format_time(self.elapsed)
        lap_card = LapCard(lap_time, self.delete_lap)
        self.laps_display.controls.append(lap_card)
        self.laps_heading.visible = True
        self.update()

    def delete_lap(self, lap_card):
        if lap_card in self.laps_display.controls:
            self.laps_display.controls.remove(lap_card)
            if not self.laps_display.controls:
                self.laps_heading.visible = False
            self.update()

    def reset(self, e: ft.ControlEvent):
        self.elapsed = 0.0
        self.elapsed_time_display.value = "00:00:00.000"
        self.laps_display.controls.clear()
        self.laps_heading.visible = False
        self.start_stop_button.disabled = False
        self.lap_button.disabled = True
        self.reset_button.disabled = True
        self.update()

    def will_unmount(self):
        if self._subscribed:
            self.timer.unsubscribe(self._timer_tick)
            self._subscribed = False
        self.running = False
