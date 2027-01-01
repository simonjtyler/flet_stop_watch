"""The clock page, with a world clock."""

import asyncio
import datetime

import flet as ft
from worldtime import CITIES, time_in


class CityCard(ft.Card):
    """Shows the time in one city, with a button to delete it."""

    def __init__(self, city, on_delete, **kwargs):
        super().__init__(**kwargs)
        self.city = city
        self.on_delete = on_delete
        self.time_text = ft.Text(size=20)
        self.show_time()
        self.content = ft.Container(
            ft.Row(
                [
                    ft.Text(city, size=20, expand=True),
                    self.time_text,
                    ft.IconButton(
                        ft.Icons.DELETE, on_click=self.delete, tooltip="Delete city"
                    ),
                ],
            ),
            padding=ft.Padding.symmetric(vertical=2, horizontal=6),
        )

    def show_time(self):
        """Put the city's time in the display, ready for the next update."""
        now = datetime.datetime.now().astimezone()  # with the time zone of this device
        self.time_text.value = time_in(self.city, now)

    def delete(self, e):
        """Ask the clock page to remove this card."""
        self.on_delete(self)


class HomeView(ft.Container):
    """Shows the current time, here and in any cities that are added."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.expand = True
        self.time_text = ft.Text(value="", size=32)
        self.city_picker = ft.Dropdown(
            label="Add a city", on_select=self.add_city, width=250, menu_height=300
        )
        self.city_cards = ft.Column(
            [], spacing=4, horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )
        self._offer_cities()
        self.content = ft.Column(
            [
                ft.Text("Current Time", size=24),
                self.time_text,
                self.city_picker,
                self.city_cards,
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
        )

    def did_mount(self):
        """Start the clock. Flet calls this when the view is added to the page."""
        self._redraw_task = self.page.run_task(self._redraw)

    def will_unmount(self):
        """Stop the clock. Flet calls this before the view is removed."""
        self._redraw_task.cancel()

    async def _redraw(self):
        """Show the times at the start of every second."""
        while True:
            now = datetime.datetime.now()
            self.time_text.value = now.strftime("%H:%M:%S")
            for card in self.city_cards.controls:
                card.show_time()
            self.update()
            # Sleep for what is left of this second. Other code runs in the meantime.
            await asyncio.sleep(1 - now.microsecond / 1_000_000)

    def _offer_cities(self):
        """List the cities that haven't been added yet."""
        added = [card.city for card in self.city_cards.controls]
        self.city_picker.options = [
            ft.DropdownOption(city) for city in CITIES if city not in added
        ]

    def add_city(self, e):
        """Add a card for the chosen city, and empty the box for the next choice."""
        self.city_cards.controls.append(CityCard(e.control.value, self.delete_city))
        self.city_picker.value = None
        self.city_picker.text = ""
        self._offer_cities()

    def delete_city(self, card):
        """Remove a city's card, and offer the city again."""
        self.city_cards.controls.remove(card)
        self._offer_cities()
