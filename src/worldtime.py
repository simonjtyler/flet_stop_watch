"""Works out the time in other cities. Like timekeeping.py, it knows nothing about the screen."""

import datetime
from zoneinfo import ZoneInfo

# Each city's name in the time zone database, which knows when clocks change for summer
CITIES = {
    "Auckland": "Pacific/Auckland",
    "Beijing": "Asia/Shanghai",
    "Delhi": "Asia/Kolkata",
    "Dubai": "Asia/Dubai",
    "Jakarta": "Asia/Jakarta",
    "Johannesburg": "Africa/Johannesburg",
    "London": "Europe/London",
    "Los Angeles": "America/Los_Angeles",
    "Melbourne": "Australia/Melbourne",
    "Nairobi": "Africa/Nairobi",
    "New York": "America/New_York",
    "Paris": "Europe/Paris",
    "Perth": "Australia/Perth",
    "São Paulo": "America/Sao_Paulo",
    "Tokyo": "Asia/Tokyo",
}


def time_in(city, now):
    """Describe the time in a city, such as "21:05 yesterday".

    now is the time here. It must include its time zone, as datetime.now().astimezone()
    does, or there is no way to tell how far apart the two places are.
    """
    there = now.astimezone(ZoneInfo(CITIES[city]))
    days_apart = (there.date() - now.date()).days
    day = {-1: " yesterday", 0: "", 1: " tomorrow"}[days_apart]
    return f"{there:%H:%M}{day}"
