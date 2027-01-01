"""The clock page."""

import asyncio
import datetime

import flet as ft


@ft.component
def HomePage():
    """Shows the current time."""
    page = ft.context.page
    now, set_now = ft.use_state(datetime.datetime.now)

    async def redraw():
        """Show the time at the start of every second."""
        while page.data == "open":
            now = datetime.datetime.now()
            set_now(now)
            # Sleep for what is left of this second. Other code runs in the meantime.
            await asyncio.sleep(1 - now.microsecond / 1_000_000)

    ft.use_effect(redraw, [])  # starts with the page, and is cancelled with it

    return ft.Row(
        [
            ft.Column(
                [
                    ft.Text("Current Time", size=24),
                    ft.Text(now.strftime("%H:%M:%S"), size=32),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                expand=True,
            )
        ]
    )
