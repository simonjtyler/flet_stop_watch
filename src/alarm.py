"""The alarm for when a timer finishes. Both versions of the app use this."""

import flet as ft
import flet_audio
from helpers import format_time


class Alarm:
    """Plays a sound, and shows a message that can be read from any page."""

    def __init__(self):
        # Flet stops a sound that nothing refers to any more, so keep it here
        self._sound = flet_audio.Audio(src="alarm.wav")  # in the assets folder

    async def ring(self, page: ft.Page, duration: float):
        """Say that the timer of this many seconds has finished."""
        length = format_time(duration, decimal_places=1)
        page.show_dialog(ft.SnackBar(f"The {length} timer has finished"))
        await self._sound.play()
