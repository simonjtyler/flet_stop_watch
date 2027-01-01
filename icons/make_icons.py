# /// script
# dependencies = ["pillow", "resvg-py"]
# ///
"""Makes the app's icon files from the SVG drawings in this folder.

Run it after changing a drawing:

    uv run icons/make_icons.py
"""

import io
from pathlib import Path

import resvg_py
from PIL import Image

DRAWINGS = Path(__file__).parent
ASSETS = DRAWINGS.parent / "src" / "assets"

# The Windows icon holds several sizes, and Windows picks the closest one.
ICO_DRAWINGS = {
    "icon_small.svg": [16, 20, 24],
    "icon.svg": [32, 40, 48, 64, 128, 256],
}


def draw(name, size):
    """Turn an SVG drawing into a square image, size pixels wide."""
    svg = (DRAWINGS / name).read_text(encoding="utf-8")
    png = resvg_py.svg_to_bytes(svg_string=svg, width=size, height=size)
    return Image.open(io.BytesIO(bytes(png))).convert("RGBA")


def draw_for_android(name, size):
    """Draw with a wide margin, as Android cuts pictures to a circle 2/3 as wide."""
    picture = Image.new("RGBA", (size, size))  # starts off see-through
    drawing = draw(name, round(size * 0.56))  # so that the buttons fit in the circle
    margin = (size - drawing.width) // 2
    picture.paste(drawing, (margin, margin))
    return picture


def main():
    draw("icon.svg", 1024).save(ASSETS / "icon.png")
    draw_for_android("icon.svg", 1024).save(ASSETS / "icon_android.png")
    draw_for_android("icon.svg", 1152).save(ASSETS / "splash_android.png")

    images = [draw(name, size) for name, sizes in ICO_DRAWINGS.items() for size in sizes]
    largest = images[-1]
    largest.save(
        ASSETS / "icon.ico",
        sizes=[image.size for image in images],
        append_images=images[:-1],
    )


if __name__ == "__main__":
    main()
