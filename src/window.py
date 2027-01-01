"""Sets up the window. Both versions of the app use this."""

import flet as ft


def set_up_window(page: ft.Page):
    """Set the window's title, size and icon."""
    page.title = "Stop Watch - Demo"
    page.window.width = 500
    page.window.max_width = 1000
    page.window.min_width = 370
    page.window.min_height = 400
    page.window.icon = "icon.ico"  # in the assets folder
