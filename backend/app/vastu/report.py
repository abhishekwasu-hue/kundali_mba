"""The Vastu report PDF. It is bought through `vastu/orders.py`; the flag stays off until the owner sets a price.
Outside production `?demo=1` makes one without a purchase."""

import unicodedata
from datetime import date, timedelta
from functools import lru_cache
from html import escape

from fastapi import APIRouter, Header, HTTPException, Query, Request, Response
from markupsafe import Markup
from sqlalchemy import select

from backend import i18n
from backend.app import heavy as load
from backend.app import pdf
from backend.app.config import get_settings
from backend.app.db import Place, PlaceName
from backend.app.deps import DB, Me, client_of, current_user, throttle
from backend.app.flags import enabled, feature
from backend.app.free import today_ist
from backend.app.gazetteer import normalise
from backend.app.money.models import ReportOrder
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
    return i18n.t(f"vastuRoom_{kind}", lang)  # the names the app uses


def css_text(value: str) -> Markup:
    """`value` for a quoted CSS string: no control characters, and CSS escapes, since a style element reads no
    HTML entities. `<` is escaped so that nothing can close the element."""
    bidi = "\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
    value = "".join(" " if unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") or c in bidi else c for c in value)
    return Markup(value.replace("\\", "\\\\").replace('"', '\\"').replace("<", "\\3C "))  # noqa: S704


def _fmt(value: float) -> str:
    return f"{value:.1f}"


def _points(polygon) -> str:
    return " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in polygon)


def _centre(polygon) -> tuple[float, float]:
    return sum(p[0] for p in polygon) / len(polygon), sum(p[1] for p in polygon) / len(polygon)


class Labels:
    """Texts of the drawing, each placed where it covers none of those placed before it."""

    def __init__(self) -> None:
        self.boxes: list[tuple[float, float, float, float]] = []

    def place(self, spots, value: str, size: float, cls: str, force: bool = False) -> str:
        """The first free spot of `spots` (centre of the baseline); "" when there is none, unless `force`."""
        letters = sum(not unicodedata.combining(c) and unicodedata.category(c) != "Mn" for c in value)
        wide, high = letters * size * 0.62, size * 1.15
        for x, y in spots:
            box = (x - wide / 2, y - size * 0.9, x + wide / 2, y - size * 0.9 + high)
            if all(box[2] <= b[0] or box[0] >= b[2] or box[3] <= b[1] or box[1] >= b[3] for b in self.boxes):
                break
        else:
            if not force:
                return ""
            x, y = spots[0]
            box = (x - wide / 2, y - size * 0.9, x + wide / 2, y - size * 0.9 + high)
        self.boxes.append(box)
        return (f'<text x="{_fmt(x)}" y="{_fmt(y)}" class="{cls}" style="font-size:{_fmt(size)}px" '
                f'text-anchor="middle">{escape(value)}</text>')  # fmt: skip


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

    body = [f'<polygon points="{path(r["polygon"])}" class="room"/>' for r in plan.get("rooms") or []]
    deities: dict[str, tuple[str, list]] = {}  # each name once, over the squares it holds
    cell = 500.0
    for square in (overlay or {}).get("squares", []):
        kind = "brahma" if square.get("brahma") else "cell"
        body.append(f'<polygon points="{path(square["polygon"])}" class="{kind}"/>')
        corners = [at(p) for p in square["polygon"]]
        cell = min(cell, max(p[0] for p in corners) - min(p[0] for p in corners))
        for deity, name in zip(square.get("deities", []), square.get("names", []), strict=False):
            short = name.split(" (")[0]
            deities.setdefault(deity.get("id", short), (short, []))[1].append(at(_centre(square["polygon"])))
    body.append(f'<polygon points="{path(outline)}" class="outline"/>')
    labels, words = Labels(), []
    near = (0, -16, 16, -30, 30)
    door = (plan.get("entrance") or {}).get("point")
    if door:
        x, y = at(door)
        body.append(f'<circle cx="{_fmt(x)}" cy="{_fmt(y)}" r="7" class="door"/>')
        labels.boxes.append((x - 7, y - 7, x + 7, y + 7))
        words.append(labels.place([(x, y + d) for d in (-12, 22, -28, 38)], _room_label("entrance", lang), 14,
                                  "roomname", force=True))  # fmt: skip
    for r in plan.get("rooms") or []:
        x, y = at(_centre(r["polygon"]))
        words.append(labels.place([(x, y + d) for d in near], _room_label(r["type"], lang), 14, "roomname",
                                  force=True))  # fmt: skip
    for name, spots in deities.values():
        middle = _centre(spots)
        size = max(5.0, min(8.0, cell / (0.62 * max(len(name), 1)) if cell else 8.0))
        choices = [(x, y + d) for x, y in (middle, *spots) for d in (3, -9, 15)]
        words.append(labels.place(choices, name, size, "deity"))
    body += words
    width, height = (max(xs) - min(xs)) * scale, (max(ys) - min(ys)) * scale
    if (north := plan.get("north_deg")) is not None:
        cx = width + 45
        body.append(
            f'<g transform="rotate({_fmt(north)} {_fmt(cx)} 45)"><path d="M{_fmt(cx)} 15 L{_fmt(cx - 9)} 70 '
            f'L{_fmt(cx)} 58 L{_fmt(cx + 9)} 70 Z" class="arrow"/></g>'
        )
        body.append(f'<text x="{_fmt(cx)}" y="90.0" class="roomname" text-anchor="middle">'
                    f'{escape(i18n.t("vastuRptDir_N", lang))}</text>')  # fmt: skip
    return (f'<svg viewBox="-30 -36 {_fmt(width + 120)} {_fmt(max(height, 100) + 72)}" '
            f'xmlns="http://www.w3.org/2000/svg">{"".join(body)}</svg>')  # fmt: skip


def place_name(db, data: dict, lang: str) -> str:
    """The town as the gazetteer writes it in the report's language, when the typed name is one it knows."""
    typed = data.get("place_name") or ""
    column = {"mr": Place.name_mr, "hi": Place.name_hi}.get(lang)
    if not typed or column is None:
        return typed
    query = (select(column, Place.latitude, Place.longitude).join(PlaceName, PlaceName.place_id == Place.id)
             .where(PlaceName.name_norm == normalise(typed)).order_by(Place.population.desc()).limit(50))  # fmt: skip
    for local, latitude, longitude in db.execute(query):
        here = data.get("latitude"), data.get("longitude")
        if local and (None in here or (abs(latitude - here[0]) < 0.5 and abs(longitude - here[1]) < 0.5)):
            return local
    return typed


def subject(rule_id: str, lang: str) -> str:
    """What a rule is about, in a few words of the report's language: never its id."""
    rule = content.rules_by_id().get(rule_id) or {}
    node = rule.get("when") or {}
    while joined := node.get("all") or node.get("any"):
        node = joined[0]
    fact, values = node.get("fact"), node.get("in") or []
    first = values[0] if values else None
    t = lambda key: i18n.t(key, lang)  # noqa: E731
    if fact == "room_zone":
        return f"{_room_label(node['room'], lang)}: {t('vastuRptDir_' + first)}"
    if fact == "room_in_center":
        return t("vastuRptCentre")
    if fact == "room_on_marma":
        return t("vastuRptMarma")
    if fact == "entrance_unclear":
        return t("vastuDoor")
    if fact == "obstruction_far":
        return t("vastuObstructions")
    if fact == "entrance_pada":
        return f"{t('vastuDoor')}: {t('vastuRptDir_' + first[0])} {i18n.num(first[1:], lang)}"
    if fact == "entrance_obstruction":
        return f"{t('vastuObstructions')}: {t('vastuObstruction_' + first)}"
    if fact == "door_fault":
        return f"{t('vastuDoor')}: {t('vastuDoorFault_' + first)}"
    if fact == "water_zone":
        where = t("vastuRptMiddle") if first == "center" else t("vastuRptDir_" + first)
        return f"{t('vastuFact_water')}: {where}"
    if fact == "tree":
        side = node["side"]
        return t("vastuTree_" + node["species"]) + (f": {t('vastuRptDir_' + side[0])}" if len(side) == 1 else "")
    if fact == "slope_down":
        return t("vastuFact_slope_down")
    if fact == "corner":
        key = "vastuRptCornerCut" if node["state"] == "cut" else "vastuRptCornerExtended"
        return t(key).replace("{corner}", t("vastuRptDir_" + node["zone"]))
    if fact == "shape":
        return t("vastuFact_outline")
    if fact == "site_test":
        for step in content.site_guide(lang)["steps"]:
            if step["site_test"] == node["name"]:
                return step["title"]
        return t("vastuFact_site_tests")
    words = content.text(rule.get("text_id"), lang)
    return words if len(words) <= 60 else words[:60].rsplit(" ", 1)[0] + "…"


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


def _sentence(words: str) -> str:
    return words[:1].upper() + words[1:]


def ayadi_checks(ayadi: dict, lang: str) -> tuple[dict, list[str]]:
    """The counts of the Ayadi checks by band, and the names of those that need attention."""
    counts, look = dict.fromkeys(BANDS, 0), []
    found = [(i18n.t("vastuRptAyaVyaya", lang), "favourable" if ayadi["aya_gt_vyaya"] else "needs_attention")]
    for key, value in ayadi["values"].items():
        if key not in ("aya", "vyaya") and value["favourable"] is not None:
            found.append((value["label"], "favourable" if value["favourable"] else "needs_attention"))
    if relation := ayadi.get("nakshatra_relation"):
        found.append((i18n.t("vastuRptBirthRelation", lang), relation["band"]))
    for name, band in found:
        counts[band] += 1
        if band == "needs_attention":
            look.append(name)
    return counts, look


def unjudged(found: dict, lang: str) -> list[str]:
    """One line each for the rooms and trees that no rule speaks about, so that silence is not read as approval."""

    def names(prefix: str, ids) -> str:
        known = i18n.strings()[lang]
        return ", ".join(dict.fromkeys(known.get(prefix + i, i) for i in ids if i))

    lines = []
    for key, prefix, ids in (
        ("vastuRptNoRuleRooms", "vastuRoom_", found.get("no_rule_rooms", [])),
        ("vastuRptSilentRooms", "vastuRoom_", [r["type"] for r in found.get("silent_rooms", [])]),
        ("vastuRptSilentTrees", "vastuTree_", [r["species"] for r in found.get("silent_trees", [])]),
    ):
        if ids:
            lines.append(i18n.t(key, lang).replace("{what}", names(prefix, ids)))
    return lines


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
    citations = []
    for result in (r for rows in grouped.values() for r in rows):  # a rule with two results is cited once
        cited = {"category": result["category"], "subject": _sentence(subject(result["rule_id"], lang)),
                 "basis": result["basis"], "source_type": result["source_type"]}  # fmt: skip
        if cited not in citations:
            citations.append(cited)
    owner = data.get("owner_profile_id")
    profile = db.get(routes.Profile, owner) if owner else None
    star = routes.nakshatra_of(db, me, owner) if profile is not None and profile.user_id == me.id else None
    sides = _sides(plan)
    ayadi, counted, step = None, None, ""
    if sides:
        ayadi = routes.ayadi_values(sides[0], sides[1], plan.get("units", "ft"), star, lang)
        counted, look = ayadi_checks(ayadi, lang)
        summary["counts"] = summary["counts"] | {b: summary["counts"][b] + counted[b] for b in BANDS}
        if look:
            step = content.text("vastu.fix.ayadi_change", lang)
            line = i18n.t("vastuRptAyadiLook", lang).replace("{what}", ", ".join(look))
            summary["look_at"] = [*summary["look_at"], {"text": line, "step_text": step}]
        subjects = [i18n.t("vastuRptAyaVyaya", lang), ayadi["values"]["yoni"]["label"],
                    i18n.t("vastuRptBirthRelation", lang)]  # fmt: skip
        citations += [
            {"category": "ayadi", "subject": name, "basis": note["basis"], "source_type": note["source_type"]}
            for name, note in zip(subjects, ayadi["notes"], strict=False)
        ]
    today = today_ist()
    muhurta = None
    muhurta_on = enabled(db, "muhurta")
    if muhurta_on:
        kind = "bhoomi_puja" if data["type"] == "plot" else "griha_pravesh"
        muhurta = _muhurta(db, me, row, kind, lang, today)
    return {
        "property": data | {"place_name": place_name(db, data, lang)}, "floor": floor, "plan": plan,
        "svg": plan_svg(plan, overlay, lang), "compass": routes.latest_compass(db, row), "results": grouped,
        "summary": summary, "citations": citations, "not_checked": len(found["not_checked"]), "ayadi": ayadi,
        "ayadi_counts": counted, "ayadi_step": step, "sides": sides, "star": star,
        "hasta_cm": content.library().ayadi["units"]["length"]["hasta_cm"], "muhurta_on": muhurta_on,
        "muhurta": muhurta, "today": today, "unjudged": unjudged(found, lang),
    }  # fmt: skip


FONTS = "/*fonts*/"  # stands in a kept page for the embedded fonts, which are megabytes


def render_html(data: dict, lang: str, font_css: str | None = None) -> str:
    """The report as one page; without `font_css` the fonts are embedded."""
    fonts = pdf._font_css() if font_css is None else font_css

    def t(key: str, **values) -> str:
        text = i18n.t(key, lang)
        for k, v in values.items():
            text = text.replace("{" + k + "}", str(v))
        return text

    def cite(basis: dict, source_type: str) -> list[str]:
        """The citation, then one line for each other source. Nothing unread is attributed to a text."""

        def named(source: dict) -> str:
            return t(f"vastuRptText_{source['text']}") if source.get("text") else ""

        def pages(value) -> str:
            return t("vastuRptPage", page=i18n.num(value, lang)) if value else ""

        if not basis.get("verified") or source_type == "modern":
            lines = [t("vastuRptTraditional")]
        else:
            parts = [named(basis)]
            if basis.get("chapter") is not None:
                parts.append(f"{t('vastuRptChapter')} {i18n.num(basis['chapter'], lang)}")
            # a verse reference is a number; a note in words is left out of other languages
            verse = str(basis.get("verse") or "")
            if verse and (lang == "en" or verse[0].isdigit()):
                parts.append(f"{t('vastuRptVerse')} {i18n.num(basis['verse'], lang)}")
            parts += [pages(basis.get("page")), t("vastuRptVerified")]
            if lang == "en" and basis.get("quote"):
                parts.append(f"\u201c{basis['quote']}\u201d")
            lines = [", ".join(p for p in parts if p)]
        for other in basis.get("variants") or []:
            says = (other.get("says") or {}).get(lang, "")
            if other.get("verified") is False:
                head = t("vastuRptTraditional")
            else:
                ref = i18n.num(other["ref"], lang) if other.get("ref") else ""
                head = ", ".join(p for p in (f"{named(other)} {ref}".strip(), pages(other.get("pages"))) if p)
            if says:
                lines.append(f"{head}: {says}")
        return lines

    html = _template().render(
        lang=lang, font_css=Markup(fonts), t=t, n=lambda v: i18n.num(v, lang), cite=cite,  # noqa: S704
        d=lambda v: i18n.fmt_date(v, lang), svg=Markup(data["svg"]), css=css_text,  # noqa: S704
        star_name=lambda index: i18n.nakshatra(index - 1, lang), **{k: v for k, v in data.items() if k != "svg"},
    )  # fmt: skip
    return pdf._plain_dashes(html, lang)


def filename(name: str, lang: str) -> str:
    return pdf.pdf_filename(name, lang).replace("_Kundli_", "_Vastu_")


class NothingToReport(Exception):
    """The floor the report was bought for is gone, or has no outline any more: the money goes back."""


def compose(db, order: ReportOrder) -> dict:
    """The paid report as it is kept: the page written once, from the property as it is now."""
    me = db.get(routes.User, order.user_id)
    row = routes.property_of(db, me, order.property_id)
    floor = decrypt(order.data_enc)["floor"]
    try:
        routes.chosen_plan(db, row, floor)
    except HTTPException as error:  # only "no such floor"
        raise NothingToReport from error
    with load.calculation(db):
        data = report_data(db, me, row, order.lang, floor)
    if not data["plan"].get("outline"):  # of the very plan the report was written from
        raise NothingToReport
    return {"kind": "vastu", "name": data["property"]["name"], "html": render_html(data, order.lang, FONTS)}


def bought_pdf(document: dict) -> bytes:
    return pdf.html_to_pdf(document["html"].replace(FONTS, pdf._font_css(), 1))


def bought(db, user_id: str, property_id: str, lang: str) -> list[ReportOrder]:
    """The orders for this property's report that were paid, the one to download first: ready, in `lang`, newest."""
    query = select(ReportOrder).where(
        ReportOrder.user_id == user_id, ReportOrder.property_id == property_id,
        ReportOrder.status.in_(("ready", "queued", "failed")))  # fmt: skip
    return list(db.scalars(query.order_by((ReportOrder.status == "ready").desc(), (ReportOrder.lang == lang).desc(),
                                          ReportOrder.created_at.desc(), ReportOrder.id)))  # fmt: skip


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
    if not demo or get_settings().production:  # never free of charge: what was bought, as it was written
        orders = bought(db, me.id, row.id, lang)
        if not orders:
            raise HTTPException(409, "priceUnavailable")
        if orders[0].status != "ready":
            raise HTTPException(409, "reportNotReady")
        document = decrypt(orders[0].document_enc)
        with load.pdf_slot(me.id, client_of(request)):
            content_ = bought_pdf(document)
        return _attachment(content_, filename(document["name"], orders[0].lang))
    with load.pdf_slot(me.id, client_of(request)):
        with load.calculation(db):
            data = report_data(db, me, row, lang, floor)
        document = pdf.html_to_pdf(render_html(data, lang))
    return _attachment(document, filename(data["property"]["name"], lang))


def _attachment(document: bytes, name: str) -> Response:
    return Response(document, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{name}"'})  # fmt: skip
