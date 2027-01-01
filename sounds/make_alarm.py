"""Makes the alarm sound that plays when a timer finishes.

Run it after changing the numbers below:

    uv run sounds/make_alarm.py
"""

import math
import struct
import wave
from pathlib import Path

ALARM = Path(__file__).parents[1] / "src" / "assets" / "alarm.wav"

SAMPLES_PER_SECOND = 22050
PITCH = 880  # vibrations a second. 880 is a high A
BEEP = 0.12  # seconds
GAP = 0.08  # seconds between beeps
PAUSE = 0.45  # seconds between groups of beeps
BEEPS_IN_A_GROUP = 4
GROUPS = 3
LOUDNESS = 0.6  # 1 is as loud as possible


def beep():
    """One beep, as a list of numbers from -1 to 1."""
    count = int(BEEP * SAMPLES_PER_SECOND)
    fade = count // 10  # fading in and out avoids a click at each end
    samples = []
    for n in range(count):
        volume = LOUDNESS * min(1, n / fade, (count - n) / fade)
        angle = 2 * math.pi * PITCH * n / SAMPLES_PER_SECOND
        samples.append(volume * math.sin(angle))
    return samples


def silence(seconds):
    return [0] * int(seconds * SAMPLES_PER_SECOND)


def main():
    group = (beep() + silence(GAP)) * BEEPS_IN_A_GROUP
    samples = (group + silence(PAUSE)) * GROUPS
    with wave.open(str(ALARM), "wb") as file:
        file.setnchannels(1)  # mono
        file.setsampwidth(2)  # each sample is a 2-byte whole number
        file.setframerate(SAMPLES_PER_SECOND)
        for sample in samples:
            file.writeframes(struct.pack("<h", int(sample * 32767)))


if __name__ == "__main__":
    main()
