"""Chart drawings for the PDF. The app draws the same layouts with CustomPainter."""

from html import escape

from backend import i18n
from engine.constants import EXALTATION, NODE_EXALTATION, PLANETS

# North Indian layout on a 300 x 300 square: centre of each house, houses 1..12 anticlockwise from the top
_NORTH = [(150, 72), (75, 30), (30, 75), (72, 150), (30, 225), (75, 270), (150, 228), (225, 270), (270, 225),
          (228, 150), (270, 75), (225, 30)]  # fmt: skip
_FRAME = "M0 0H300V300H0Z M0 0L300 300 M300 0L0 300 M150 0L300 150L150 300L0 150Z"


def _svg(body: list[str], width: int = 300, height: int = 300) -> str:
    return f'<svg viewBox="-2 -2 {width + 4} {height + 4}" xmlns="http://www.w3.org/2000/svg">{"".join(body)}</svg>'


def _text(x: float, y: float, value: str, cls: str = "p", anchor: str = "middle") -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}">{escape(value)}</text>'


def planet_label(p: dict, lang: str) -> str:
    marks = "".join(
        i18n.t(key, lang)
        for flag, key in (("retrograde", "markRetro"), ("combust", "markCombust"), ("exalted", "markExalted"))
        if p[flag]
    )
    abbr = i18n.glossary()["planets"][p["id"]]["abbr"][lang]
    return f"{abbr}({marks})" if marks else abbr


def north_chart(data: dict, lang: str) -> str:
    body = [f'<path d="{_FRAME}" class="frame"/>']
    for house, (x, y) in enumerate(_NORTH):
        sign = (data["lagna_sign"] + house) % 12
        labels = [planet_label(p, lang) for p in data["planets_by_sign"][sign]]
        rows = [labels[i : i + 2] for i in range(0, len(labels), 2)]
        top = y - 8 * len(rows)
        body.append(_text(x, top, i18n.num(sign + 1, lang), "n"))
        body += [_text(x, top + 16 * (i + 1), " ".join(r)) for i, r in enumerate(rows)]
    return _svg(body)


def sav_chart(sav: dict, lang: str) -> str:
    body = [f'<path d="{_FRAME}" class="frame"/>']
    for house, (x, y) in enumerate(_NORTH):
        points = sav["by_house"][house]
        band = "good" if points >= 30 else "mid" if points >= 25 else "low"
        body.append(f'<circle cx="{x}" cy="{y}" r="15" class="{band}"/>')
        body.append(_text(x, y + 5, i18n.num(points, lang), "onpoint"))
        body.append(_text(x, y - 19, i18n.num((sav["lagna_sign"] + house) % 12 + 1, lang), "n"))
    return _svg(body)


def shadbala_chart(rows: list[dict], lang: str) -> str:
    top = max(2.0, max(r["ratio"] for r in rows))
    scale = 300 / top
    body = []
    for i, row in enumerate(rows):
        y = i * 26 + 6
        cls = "good" if row["ratio"] >= 1 else "mid"
        body.append(_text(72, y + 13, i18n.planet(row["id"], lang), anchor="end"))
        body.append(f'<rect x="80" y="{y}" width="{row["ratio"] * scale:.1f}" height="17" rx="3" class="{cls}"/>')
        # a column of its own: beside its bar, a value near 1.00 was struck through by the guide line
        body.append(_text(392, y + 13, i18n.num(f"{row['ratio']:.2f}", lang), anchor="start"))
    line = 80 + scale
    body.append(f'<line x1="{line:.1f}" y1="0" x2="{line:.1f}" y2="{len(rows) * 26 + 4}" class="guide"/>')
    return _svg(body, 430, len(rows) * 26 + 6)


# --- Detailed patrika: north, south and east styles with marks that read in black and white -------------------------

STYLES = ("north", "south", "east")
# column and row of each sign (Aries first) in the fixed South Indian grid
_SOUTH_CELLS = [(1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (3, 3), (2, 3), (1, 3), (0, 3), (0, 2), (0, 1), (0, 0)]
# East Indian chart: centre of each sign's cell, Aries at the top, anticlockwise; corner squares are cut in two
_EAST = [(150, 50), (68, 30), (30, 68), (50, 150), (30, 232), (68, 270), (150, 250), (232, 270), (270, 232),
         (250, 150), (270, 68), (232, 30)]  # fmt: skip
_EAST_FRAME = ("M0 0H300V300H0Z M100 0V300 M200 0V300 M0 100H300 M0 200H300 "
               "M0 0L100 100 M300 0L200 100 M0 300L100 200 M300 300L200 200")  # fmt: skip
_SOUTH_FRAME = "M0 0H300V300H0Z M75 0V300 M225 0V300 M0 75H300 M0 225H300 M150 0V75 M150 225V300 M0 150H75 M225 150H300"


def is_debilitated(planet_id: str, sign: int) -> bool:
    exalted = NODE_EXALTATION.get(planet_id)
    if exalted is None:
        exalted = EXALTATION[planet_id][0]
    return sign == (exalted + 6) % 12


def marked_label(p: dict, sign: int, lang: str) -> str:
    """Abbreviation with (retrograde)(combust) in letters and exalted / debilitated as arrows."""
    out = i18n.glossary()["planets"][p["id"]]["abbr"][lang]
    out += "".join(f"({i18n.t(k, lang)})" for f, k in (("retrograde", "markRetro"), ("combust", "markCombust"))
                   if p.get(f))  # fmt: skip
    return out + ("↑" if p.get("exalted") else "↓" if is_debilitated(p["id"], sign) else "")


def chart_key(lang: str) -> list[tuple[str, str]]:
    """(symbol, meaning) for every abbreviation and mark a detailed chart can show."""
    planets = i18n.glossary()["planets"]
    return [(planets[i]["abbr"][lang], planets[i][lang]) for i in PLANETS] + [
        (f"({i18n.t('markRetro', lang)})", i18n.t("dpRetro", lang)),
        (f"({i18n.t('markCombust', lang)})", i18n.t("dpCombust", lang)),
        ("↑", i18n.t("dpExalted", lang)),
        ("↓", i18n.t("dpDebilitated", lang)),
    ]


def points_tone(points: list[int], value: int) -> str:
    """Bindu bands: a BAV (0-8 a sign) and the SAV are read on different scales."""
    good, mid = (5, 4) if max(points) <= 8 else (30, 25)
    return "good" if value >= good else "mid" if value >= mid else "low"


def _place(style: str, sign: int, lagna: int | None) -> tuple[float, float, bool]:
    """Centre of the sign's cell and whether only one label fits across it."""
    if style == "north" and lagna is not None:
        x, y = _NORTH[(sign - lagna) % 12]
        return x, y, x < 45 or x > 255
    if style == "east":
        return (*_EAST[sign], False)
    col, row = _SOUTH_CELLS[sign]
    return col * 75 + 37.5, row * 75 + 40, False


def detailed_chart(data: dict, lang: str, style: str = "north", points: list[int] | None = None) -> str:
    """`data` is shaped like part1["charts"]["d1"]; `points` are by house (the first is the lagna's sign)."""
    lagna = data.get("lagna_sign")
    if style not in STYLES:
        raise ValueError(f"unknown chart style: {style}")
    if lagna is None and style == "north":
        style = "south"
    frame = {"north": _FRAME, "south": _SOUTH_FRAME, "east": _EAST_FRAME}[style]
    body = [f'<path d="{frame}" class="frame"/>']
    cells = data.get("planets_by_sign") or [[]] * 12
    for sign in range(12):
        x, y, narrow = _place(style, sign, lagna)
        labels = [] if points else [marked_label(p, sign, lang) for p in cells[sign]]
        rows = []
        for label in labels:  # two to a row while they fit across the cell
            limit = 5 if narrow and len(labels) <= 4 else 9
            if rows and len(rows[-1]) + 1 + len(label) <= limit:
                rows[-1] += f" {label}"
            else:
                rows.append(label)
        size = 15 if len(labels) <= 3 else 13 if len(labels) <= 5 else 11
        if style == "east" and x in (30, 68, 232, 270):  # the corner triangles are small
            size = min(size, 12)
        top = y - (size + 2) * len(rows) / 2
        number = i18n.num(sign + 1, lang)
        if lagna is not None and style != "north" and sign == lagna:
            number += f" {i18n.t('dpLagnaShort', lang)}"
        if points:
            house = (sign - (lagna or 0)) % 12
            tone = points_tone(points, points[house])
            body.append(f'<circle cx="{x}" cy="{y + 6}" r="14" class="pt {tone}"/>')
            if tone == "good":  # a second ring, so that the band shows without colour
                body.append(f'<circle cx="{x}" cy="{y + 6}" r="17" class="ring"/>')
            body.append(_text(x, y - 16, number, "n"))
            body.append(_text(x, y + 11, i18n.num(points[house], lang), "p"))
            continue
        body.append(_text(x, top + 3, number, "n"))
        body += [f'<text x="{x:.1f}" y="{top + (size + 2) * (i + 1) + 2:.1f}" class="p" font-size="{size}" '
                 f'text-anchor="middle">{escape(r)}</text>' for i, r in enumerate(rows)]  # fmt: skip
    return _svg(body)
