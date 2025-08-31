import re


def format_time(seconds, show_ms=True, decimal_places=3, sep=":"):
    """Formats the given time in seconds into a hh:mm:ss string, with optional milliseconds."""
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    if show_ms:
        power = 10**decimal_places
        ms = round((seconds % 1) * power)
        if ms == power:
            ms = 0
            s += 1
        return f"{h:02}{sep}{m:02}{sep}{s:02}.{ms:0{decimal_places}}"
    else:
        return f"{h:02}{sep}{m:02}{sep}{s:02}"


def match_time_format(value):
    """Matches a time string in the format hh:mm:ss, mm:ss, or just seconds. Returns the total seconds."""
    seconds, ms = None, None
    # Match hh:mm:ss, mm:ss, or just seconds (with optional decimal)
    pattern_hms = r"^(\d+):(\d{1,2}):(\d{1,2})(?:\.(\d+))?$"
    pattern_ms = r"^(\d+):(\d{1,2})(?:\.(\d+))?$"
    pattern_s = r"^(\d+)(?:\.(\d+))?$"
    if match := re.match(pattern_hms, value):
        h, m, s, ms = match.groups()
        seconds = int(h) * 3600 + int(m) * 60 + int(s)
    elif match := re.match(pattern_ms, value):
        m, s, ms = match.groups()
        seconds = int(m) * 60 + int(s)
    elif match := re.match(pattern_s, value):
        s, ms = match.groups()
        seconds = int(s)
    if seconds is not None and ms:
        seconds += float(f"0.{ms}")
    return seconds
