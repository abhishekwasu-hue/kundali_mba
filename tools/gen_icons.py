"""Draws the app's mandala mark and writes every launcher icon, favicon and splash image for web, Android and iOS.

    python tools/gen_icons.py        (needs Pillow)
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw

APP = Path(__file__).resolve().parents[1] / "app"
NAVY = (15, 18, 38, 255)  # theme.dart: Tokens.dark.background
SAFFRON = (255, 183, 77, 255)  # theme.dart: Tokens.dark.primary
CREAM = (255, 227, 188, 255)
OVER = 4  # drawn this much larger, then scaled down for smooth edges


def petal(cx, cy, angle, inner, outer, half_width):
    """The outline of a pointed petal that lies along `angle` between the two radii."""
    ux, uy = math.cos(angle), math.sin(angle)
    steps = [i / 24 for i in range(25)]
    side = [(inner + (outer - inner) * t, half_width * math.sin(math.pi * t)) for t in steps]
    outline = side + [(along, -across) for along, across in reversed(side)]
    return [(cx + ux * a - uy * w, cy + uy * a + ux * w) for a, w in outline]


def mark(size, scale=0.86, background=None, corner=0.0):
    """The mandala, `scale` of the canvas wide. Small sizes are drawn with fewer, heavier parts."""
    n = size * OVER
    image = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    if background:
        draw.rounded_rectangle((0, 0, n - 1, n - 1), radius=int(n * corner), fill=background)
    c, r = n / 2, n * scale / 2
    small = size * scale < 72

    def ring(radius, width, color=SAFFRON):
        box = (c - radius, c - radius, c + radius, c + radius)
        draw.ellipse(box, outline=color, width=max(OVER, round(width)))

    def dot(x, y, radius, color):
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color)

    ring(r * 0.97, r * (0.1 if small else 0.045))
    count = 8 if small else 12
    for i in range(count):
        a = 2 * math.pi * i / count - math.pi / 2
        length, width = (0.84, 0.17) if small else (0.74, 0.11)
        draw.polygon(petal(c, c, a, r * 0.2, r * length, r * width), fill=SAFFRON)
        if not small:
            b = a + math.pi / count
            dot(c + math.cos(b) * r * 0.77, c + math.sin(b) * r * 0.77, r * 0.05, CREAM)
    if not small:
        ring(r * 0.87, r * 0.02)
    dot(c, c, r * 0.27, background or NAVY)
    ring(r * 0.27, r * (0.09 if small else 0.045), CREAM)
    dot(c, c, r * 0.11, CREAM)
    return image.resize((size, size), Image.LANCZOS)


def save(path, image, opaque=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    (image.convert("RGB") if opaque else image).save(path, optimize=True)


def tile(size, corner=0.22, scale=0.82):
    return mark(size, scale, NAVY, corner)


def main():
    web = APP / "web"
    save(web / "favicon.png", tile(64, scale=0.9))
    for size in (192, 512):
        save(web / f"icons/Icon-{size}.png", tile(size))
        # a launcher may cut a maskable icon down to the inner circle of 80%
        save(web / f"icons/Icon-maskable-{size}.png", tile(size, corner=0, scale=0.68))
    save(web / "icons/apple-touch-icon.png", tile(180, corner=0, scale=0.78), opaque=True)
    save(web / "icons/splash-mark.png", mark(384, scale=0.98))

    res = APP / "android/app/src/main/res"
    for density, factor in (("mdpi", 1), ("hdpi", 1.5), ("xhdpi", 2), ("xxhdpi", 3), ("xxxhdpi", 4)):
        save(res / f"mipmap-{density}/ic_launcher.png", tile(round(48 * factor)))
        # adaptive icon: a 108 dp layer of which only the middle 66 dp are sure to be seen
        save(res / f"mipmap-{density}/ic_launcher_foreground.png", mark(round(108 * factor), scale=60 / 108))
        save(res / f"drawable-{density}/launch_mark.png", mark(round(128 * factor), scale=0.98))

    assets = APP / "ios/Runner/Assets.xcassets"
    for path in (assets / "AppIcon.appiconset").glob("*.png"):
        with Image.open(path) as old:
            size = old.width
        save(path, tile(size, corner=0, scale=0.8), opaque=True)
    for name, size in (("LaunchImage.png", 168), ("LaunchImage@2x.png", 336), ("LaunchImage@3x.png", 504)):
        save(assets / f"LaunchImage.imageset/{name}", mark(size, scale=0.9))


if __name__ == "__main__":
    main()
