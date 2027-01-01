"""Converts between seconds and text such as 01:30:00."""

import re

# At least 60 redraws a second, as fast as most screens. This looks too short for 60, but
# Windows sleeps in steps of about 0.016 seconds, and a longer sleep can take two steps.
REDRAW_SECONDS = 0.012


def format_time(seconds, show_ms=True, decimal_places=3, sep=":"):
    """Formats the given time in seconds into a hh:mm:ss string, with optional milliseconds."""
    fraction = ""
    if show_ms:
        # Round before splitting, so that 59.9996 becomes 1:00.000 and not 0:60.000
        power = 10**decimal_places
        seconds, ms = divmod(round(seconds * power), power)
        fraction = f".{ms:0{decimal_places}}"
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h:02}{sep}{m:02}{sep}{s:02}{fraction}"


def match_time_format(value):
    """Matches a time string in the format hh:mm:ss, mm:ss, or just seconds. Returns the total seconds."""
    seconds, ms = None, None
    # Match hh:mm:ss, mm:ss, or just seconds (with optional decimal). {1,2} means one or
    # two digits, so these also keep the time under 100 hours. [0-5]?\d is 0 to 59.
    pattern_hms = r"^(\d{1,2}):([0-5]?\d):([0-5]?\d)(?:\.(\d+))?$"
    pattern_ms = r"^(\d{1,3}):([0-5]?\d)(?:\.(\d+))?$"
    pattern_s = r"^(\d{0,5})(?:\.(\d+))?$"
    if match := re.match(pattern_hms, value):
        h, m, s, ms = match.groups()
        seconds = int(h) * 3600 + int(m) * 60 + int(s)
    elif match := re.match(pattern_ms, value):
        m, s, ms = match.groups()
        seconds = int(m) * 60 + int(s)
    elif match := re.match(pattern_s, value):
        s, ms = match.groups()
        seconds = int(s or 0)  # there are no digits before the point in .5
    if seconds is not None and ms:
        seconds += float(f"0.{ms}")
    return seconds
