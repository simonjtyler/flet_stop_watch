"""The clock page, with a world clock."""

import asyncio
import datetime

import flet as ft
from worldtime import CITIES, time_in


@ft.component
def CityCard(city, time, on_delete):
    """Shows the time in one city, with a button to delete it."""
    return ft.Card(
        ft.Container(
            ft.Row(
                [
                    ft.Text(city, size=20, expand=True),
                    ft.Text(time, size=20),
                    ft.IconButton(
                        ft.Icons.DELETE,
                        on_click=lambda: on_delete(city),
                        tooltip="Delete city",
                    ),
                ],
            ),
            padding=ft.Padding.symmetric(vertical=2, horizontal=6),
        )
    )


@ft.component
def HomePage(cities, set_cities):
    """Shows the current time, here and in any cities that are added.

    App keeps the list of cities, so that it isn't lost when the page changes.
    """
    page = ft.context.page
    now, set_now = ft.use_state(datetime.datetime.now)

    async def redraw():
        """Show the times at the start of every second."""
        while page.data == "open":
            now = datetime.datetime.now()
            set_now(now)
            # Sleep for what is left of this second. Other code runs in the meantime.
            await asyncio.sleep(1 - now.microsecond / 1_000_000)

    ft.use_effect(redraw, [])  # starts with the page, and is cancelled with it

    def add_city(e):
        # Not e.control.value, which is empty again if the clock has just redrawn the page
        set_cities([*cities, e.data])

    def delete_city(city):
        set_cities([c for c in cities if c != city])

    now_with_zone = now.astimezone()  # with the time zone of this device
    return ft.Row(  # fills the width of the window
        [
            ft.Column(
                [
                    ft.Text("Current Time", size=24),
                    ft.Text(now.strftime("%H:%M:%S"), size=32),
                    ft.Dropdown(
                        label="Add a city",
                        value=None,  # empty again after each choice
                        text="",
                        options=[ft.DropdownOption(c) for c in CITIES if c not in cities],
                        on_select=add_city,
                        width=250,
                        menu_height=300,
                    ),
                    ft.Column(
                        [
                            CityCard(
                                city,
                                time_in(city, now_with_zone),
                                delete_city,
                                key=city,
                            )
                            for city in cities
                        ],
                        spacing=4,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                scroll=ft.ScrollMode.AUTO,
                expand=True,
            )
        ]
    )
