"""The Vastu report PDF. It is not on sale: the flag is off until the owner sets a price and the purchase is built,
so outside production `?demo=1` is the only way to make one."""

from datetime import date, timedelta
from functools import lru_cache
from html import escape

from fastapi import APIRouter, Header, HTTPException, Query, Request, Response
from markupsafe import Markup

from backend import i18n
from backend.app import heavy as load
from backend.app import pdf
from backend.app.config import get_settings
from backend.app.deps import DB, Me, client_of, current_user, throttle
from backend.app.flags import feature
from backend.app.free import today_ist
from backend.app.security import check_download_key, decrypt, make_download_key
from backend.app.vastu import content, routes
from backend.app.vastu.models import VastuProperty
from backend.narrator.schema import Lang

MUHURTA_DAYS = 60
MUHURTA_SHOWN = 5
MAX_AYADI_SIDE = 100_000
BANDS = ("favourable", "neutral", "needs_attention")

router = APIRouter(prefix="/api/v1/vastu", tags=["V"], dependencies=[feature("vastu"), feature("vastu_report")])


@lru_cache(maxsize=1)
def _template():
    return pdf._environment().get_template("vastu.html")


def _room_label(kind: str, lang: str) -> str:
    return i18n.t(f"vastuRptRoom_{kind}", lang)


def _fmt(value: float) -> str:
    return f"{value:.1f}"


def _points(polygon) -> str:
    return " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in polygon)


def _centre(polygon) -> tuple[float, float]:
    return sum(p[0] for p in polygon) / len(polygon), sum(p[1] for p in polygon) / len(polygon)


def plan_svg(plan: dict, overlay: dict | None, lang: str) -> str:
    """The plan with the mandala grid over it, in the plan's own directions: north is where the arrow points."""
    outline = plan.get("outline")
    if not outline:
        return ""
    shapes = [outline, *(r["polygon"] for r in plan.get("rooms") or [])]
    shapes += [s["polygon"] for s in (overlay or {}).get("squares", [])]
    xs = [x for shape in shapes for x, _ in shape]
    ys = [y for shape in shapes for _, y in shape]
    span = max(max(xs) - min(xs), max(ys) - min(ys)) or 1.0
    scale = 500 / span

    def at(point):
        return (point[0] - min(xs)) * scale, (point[1] - min(ys)) * scale

    def path(polygon):
        return _points([at(p) for p in polygon])

    def label(point, value, cls):
        x, y = point
        return f'<text x="{_fmt(x)}" y="{_fmt(y)}" class="{cls}" text-anchor="middle">{escape(value)}</text>'

    body = [f'<polygon points="{path(r["polygon"])}" class="room"/>' for r in plan.get("rooms") or []]
    for square in (overlay or {}).get("squares", []):
        kind = "brahma" if square.get("brahma") else "cell"
        body.append(f'<polygon points="{path(square["polygon"])}" class="{kind}"/>')
        for i, name in enumerate(square.get("names", [])[:2]):
            x, y = at(_centre(square["polygon"]))
            body.append(label((x, y + i * 8), name, "deity"))
    body.append(f'<polygon points="{path(outline)}" class="outline"/>')
    for r in plan.get("rooms") or []:
        body.append(label(at(_centre(r["polygon"])), _room_label(r["type"], lang), "roomname"))
    if door := (plan.get("entrance") or {}).get("point"):
        x, y = at(door)
        body.append(f'<circle cx="{_fmt(x)}" cy="{_fmt(y)}" r="7" class="door"/>')
        body.append(label((x, y - 11), _room_label("entrance", lang), "roomname"))
    width, height = (max(xs) - min(xs)) * scale, (max(ys) - min(ys)) * scale
    if (north := plan.get("north_deg")) is not None:
        cx = width + 45
        body.append(
            f'<g transform="rotate({_fmt(north)} {_fmt(cx)} 45)"><path d="M{_fmt(cx)} 15 L{_fmt(cx - 9)} 70 '
            f'L{_fmt(cx)} 58 L{_fmt(cx + 9)} 70 Z" class="arrow"/></g>'
        )
        body.append(label((cx, 90), i18n.t("vastuRptDir_N", lang), "roomname"))
    return (f'<svg viewBox="-20 -20 {_fmt(width + 110)} {_fmt(max(height, 100) + 40)}" '
            f'xmlns="http://www.w3.org/2000/svg">{"".join(body)}</svg>')  # fmt: skip


def _sides(plan: dict) -> tuple[float, float] | None:
    """Length and breadth of the outline's bounding rectangle, the longer side first."""
    outline = plan.get("outline")
    if not outline:
        return None
    sides = [max(p[i] for p in outline) - min(p[i] for p in outline) for i in (0, 1)]
    long, short = max(sides), min(sides)
    return (long, short) if short > 0 and long <= MAX_AYADI_SIDE else None


def _muhurta(db, me, row: VastuProperty, kind: str, lang: str, today: date) -> dict | None:
    data = decrypt(row.data_enc)
    if data.get("latitude") is None or data.get("longitude") is None:
        return None
    try:
        found = routes.muhurta_of(db, me, row, kind, today, today + timedelta(days=MUHURTA_DAYS - 1), lang)
    except HTTPException as error:
        if error.status_code != 422:  # a place without a sunrise: the report says there is none
            raise
        return None
    sections = {s["id"]: s for s in found["text"]["sections"]}
    return {"title": found["text"]["title"], "items": sections.get("windows", {}).get("items", [])[:MUHURTA_SHOWN]}


def report_data(db, me, row: VastuProperty, lang: str, floor: int | None) -> dict:
    data = decrypt(row.data_enc)
    floor, plan = routes.chosen_plan(db, row, floor)
    overlay = None
    if plan.get("outline") and plan.get("north_deg") is not None:
        overlay = routes.overlay(plan, 81, lang)
    found, summary = routes.evaluation(db, plan)
    found, summary = content.resolve(found, lang), content.resolve(summary, lang)
    grouped: dict[str, list] = {}
    for result in sorted(found["results"], key=lambda r: (r["category"], BANDS.index(r["band"]))):
        grouped.setdefault(result["category"], []).append(result)
    owner = data.get("owner_profile_id")
    profile = db.get(routes.Profile, owner) if owner else None
    star = routes.nakshatra_of(db, me, owner) if profile is not None and profile.user_id == me.id else None
    sides = _sides(plan)
    ayadi = None
    if sides:
        ayadi = routes.ayadi_values(sides[0], sides[1], plan.get("units", "ft"), star, lang)
    today = today_ist()
    kind = "bhoomi_puja" if data["type"] == "plot" else "griha_pravesh"
    return {
        "property": data, "floor": floor, "plan": plan, "svg": plan_svg(plan, overlay, lang),
        "compass": routes.latest_compass(db, row), "results": grouped, "summary": summary,
        "not_checked": len(found["not_checked"]), "ayadi": ayadi, "sides": sides, "star": star,
        "muhurta": _muhurta(db, me, row, kind, lang, today), "today": today,
    }  # fmt: skip


def render_html(data: dict, lang: str) -> str:
    def t(key: str, **values) -> str:
        text = i18n.t(key, lang)
        for k, v in values.items():
            text = text.replace("{" + k + "}", str(v))
        return text

    def cite(basis: dict) -> str:
        parts = [t(f"vastuRptText_{basis['text']}") if basis.get("text") else ""]
        if basis.get("chapter") is not None:
            parts.append(f"{t('vastuRptChapter')} {i18n.num(basis['chapter'], lang)}")
        # a verse reference is a number; a note in words (on unverified lists) is left out of other languages
        verse = str(basis.get("verse") or "")
        if verse and (lang == "en" or verse[0].isdigit()):
            parts.append(f"{t('vastuRptVerse')} {i18n.num(basis['verse'], lang)}")
        parts.append(t("vastuRptVerified" if basis.get("verified") else "vastuRptUnverified"))
        return ", ".join(p for p in parts if p)

    html = _template().render(
        lang=lang, font_css=Markup(pdf._font_css()), t=t, n=lambda v: i18n.num(v, lang), cite=cite,  # noqa: S704
        d=lambda v: i18n.fmt_date(v, lang), svg=Markup(data["svg"]), **{k: v for k, v in data.items() if k != "svg"},  # noqa: S704
    )  # fmt: skip
    return pdf._plain_dashes(html, lang)


def filename(name: str, lang: str) -> str:
    return pdf.pdf_filename(name, lang).replace("_Kundli_", "_Vastu_")


@router.get("/properties/{property_id}/report/pdf-key")
def pdf_key(property_id: str, db: DB, me: Me):
    routes.account(me)
    routes.property_of(db, me, property_id)
    return {"key": make_download_key(property_id)}


@router.get("/properties/{property_id}/report/pdf")
def report_pdf(
    request: Request, property_id: str, db: DB, lang: Lang = "en", floor: int | None = Query(None, ge=-5, le=100),
    demo: bool = False, key: str = Query("", max_length=200), authorization: str = Header(""),
):  # fmt: skip
    throttle(request, "vastu-pdf", 60)
    if key:
        row = db.get(VastuProperty, property_id) if check_download_key(key, property_id) else None
        if row is None:
            raise HTTPException(401, "not signed in")
        me = db.get(routes.User, row.user_id)
    else:
        me = routes.account(current_user(db, authorization))
        row = routes.property_of(db, me, property_id)
    if not demo or get_settings().production:
        raise HTTPException(409, "priceUnavailable")  # no price and no purchase yet; never free of charge
    with load.pdf_slot(me.id, client_of(request)):
        with load.calculation(db):
            data = report_data(db, me, row, lang, floor)
        document = pdf.html_to_pdf(render_html(data, lang))
    name = filename(data["property"]["name"], lang)
    return Response(document, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{name}"'})  # fmt: skip
