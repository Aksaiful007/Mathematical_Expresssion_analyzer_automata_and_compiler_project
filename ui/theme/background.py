
"""
Mathematical Expression Analyzer

Module: ui/theme/background.py
Purpose: Generate an optimized navy atmospheric dashboard background.
"""

from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter, ImageTk


@lru_cache(maxsize=4)
def create_background(width=1440, height=900):
    """
    Generate and cache a navy gradient with visible blue and cyan glow.
    """

    width = max(1, int(width))
    height = max(1, int(height))

    # --------------------------------------------------
    # BASE NAVY GRADIENT
    # --------------------------------------------------

    top = (5, 13, 32)
    bottom = (9, 25, 55)

    gradient = Image.new("RGB", (1, height))
    pixels = []

    for y in range(height):
        ratio = y / max(height - 1, 1)

        color = tuple(
            int(top[i] * (1 - ratio) + bottom[i] * ratio)
            for i in range(3)
        )

        pixels.append(color)

    gradient.putdata(pixels)

    image = gradient.resize(
        (width, height),
        Image.Resampling.BILINEAR,
    ).convert("RGBA")

    # --------------------------------------------------
    # AMBIENT BLUE AND CYAN GLOW
    # --------------------------------------------------

    glow_layer = Image.new(
        "RGBA",
        (width, height),
        (0, 0, 0, 0),
    )

    glow_draw = ImageDraw.Draw(glow_layer)

    glow_draw.ellipse(
        (-width * 0.35, height * 0.05,
         width * 0.48, height * 1.15),
        fill=(16, 91, 220, 125),
    )

    glow_draw.ellipse(
        (width * 0.30, -height * 0.45,
         width * 1.05, height * 0.55),
        fill=(24, 105, 235, 110),
    )

    glow_draw.ellipse(
        (width * 0.58, height * 0.40,
         width * 1.25, height * 1.20),
        fill=(0, 155, 190, 95),
    )

    glow_layer = glow_layer.filter(
        ImageFilter.GaussianBlur(
            radius=max(35, int(min(width, height) * 0.12))
        )
    )

    image = Image.alpha_composite(
        image,
        glow_layer,
    )

    # --------------------------------------------------
    # SUBTLE DOT TEXTURE
    # --------------------------------------------------

    texture = Image.new(
        "RGBA",
        (width, height),
        (0, 0, 0, 0),
    )

    texture_draw = ImageDraw.Draw(texture)

    spacing = 42

    for x in range(25, width, spacing):
        for y in range(25, height, spacing):
            texture_draw.point(
                (x, y),
                fill=(160, 200, 255, 30),
            )

    image = Image.alpha_composite(
        image,
        texture,
    )

    return image.convert("RGB")


# --------------------------------------------------
# TKINTER PHOTO IMAGE
# --------------------------------------------------

_photo_cache = {}


def create_background_photo(width=1440, height=900):
    """
    Return a cached Tk-compatible background image.
    """

    key = (int(width), int(height))

    if key not in _photo_cache:
        background = create_background(*key)

        _photo_cache[key] = ImageTk.PhotoImage(
            background
        )

    return _photo_cache[key]
