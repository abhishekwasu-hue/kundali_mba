"""Chart drawings for the PDF. The app draws the same layouts with CustomPainter."""

from html import escape

from backend import i18n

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
