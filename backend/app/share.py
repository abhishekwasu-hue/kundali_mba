"""Module H, share cards: a horoscope or a chart as a picture. No birth detail or name unless the user asks."""

from datetime import date
from functools import lru_cache
from typing import Literal

from fastapi import APIRouter, Header, HTTPException, Query, Request, Response
from jinja2 import Environment
from markupsafe import Markup
from playwright.sync_api import sync_playwright

from backend import i18n
from backend.app import charts_svg, free_narrator
from backend.app import heavy as load
from backend.app.config import get_settings
from backend.app.db import Profile
from backend.app.deps import DB, client_of, current_user, throttle
from backend.app.flags import feature
from backend.app.free import chart_of, heavy, horoscope_facts, owned, today_ist
from backend.app.part1 import _chart_data
from backend.app.pdf import _font_css, _plain_dashes, _semaphore
from backend.app.security import decrypt
from backend.narrator.schema import Lang
from engine.constants import PLANETS

router = APIRouter(prefix="/api/v1/share", tags=["H"], dependencies=[feature("share_cards")])
WIDTH = 540

_CARD = Environment(autoescape=True).from_string("""<!doctype html><html lang="{{ lang }}"><meta charset="utf-8">
<style>{{ font_css }}
body{margin:0;width:540px;background:#14183a;color:#f4f2fa;
  font-family:'Mukta','Inter',sans-serif;font-size:20px;line-height:1.5}
main{padding:32px}h1{font-size:28px;color:#ffb74d;margin:0 0 4px}h2{font-size:21px;color:#4dd0e1;margin:16px 0 4px}
p{margin:4px 0}small{color:#c0c3dc;font-size:15px}svg{width:100%;margin-top:12px}
.frame{fill:none;stroke:#ffb74d;stroke-width:2}text{fill:#f4f2fa;font-size:14px}.n{fill:#c0c3dc;font-size:11px}
</style><main><h1>{{ title }}</h1>{% if subtitle %}<p>{{ subtitle }}</p>{% endif %}
{% if svg %}{{ svg }}{% endif %}{% for s in sections %}<h2>{{ s.heading }}</h2>
{% for item in s['items'] %}<p>{{ item }}</p>{% endfor %}{% endfor %}
<p><small>{{ footer }}</small></p></main></html>""")


def png_of(html: str) -> bytes:
    options = {}
    if path := get_settings().chromium_path:
        options["executable_path"] = path
    with _semaphore(), sync_playwright() as p:
        browser = p.chromium.launch(**options)
        try:
            page = browser.new_page(java_script_enabled=False, viewport={"width": WIDTH, "height": 540})
            page.route("**/*", lambda route: route.abort())  # everything is inline; nothing may be fetched
            page.set_content(html, wait_until="load")
            return page.screenshot(type="png", full_page=True)
        finally:
            browser.close()


def card_html(lang: str, title: str, subtitle: str = "", svg: str = "", sections: list | None = None) -> str:
    footer = f"{i18n.t('appName', lang)} · {i18n.t('disclaimer', lang)}"
    html = _CARD.render(lang=lang, font_css=Markup(_font_css()), title=title, subtitle=subtitle,  # noqa: S704
                        svg=Markup(svg), sections=sections or [], footer=footer)  # noqa: S704
    return _plain_dashes(html, lang)


@lru_cache(maxsize=128)  # twelve signs, three languages, a few days
def _horoscope_card(sign: int, day: date, lang: str) -> bytes:
    document, _ = free_narrator.compose_horoscope(horoscope_facts("day", day, sign), lang, set())
    title = f"{i18n.sign(sign, lang)} · {i18n.fmt_date(day, lang)}"
    with load.render(f"card:{sign}:{lang}"):  # only a card not made before reaches the browser
        return png_of(card_html(lang, title, sections=document["sections"]))


def _png(content: bytes) -> Response:
    return Response(content, media_type="image/png")


@router.get("/horoscope/{sign}.png")
def horoscope_card(request: Request, sign: int, lang: Lang = "en"):
    if not 0 <= sign <= 11:
        raise HTTPException(404, "not found")
    throttle(request, "share", 120)
    return _png(_horoscope_card(sign, today_ist(), lang))


@router.get("/chart/{profile_id}.png")
def chart_card(
    request: Request, profile_id: str, db: DB, lang: Lang = "en",
    details: Literal["none", "name", "birth"] = Query("none"), authorization: str = Header(""),
):
    me = current_user(db, authorization)
    profile = decrypt(owned(db, Profile, profile_id, me).data_enc)
    heavy(me.id)
    chart = chart_of(profile["birth"])
    data = _chart_data(chart, chart.lagna.sign, {p: chart.planets[p].sign for p in PLANETS})
    title, subtitle = i18n.t("shareChartTitle", lang), ""
    if details != "none":
        subtitle = profile["name"]
    if details == "birth":
        born = profile["birth"]
        day = i18n.fmt_date(date.fromisoformat(str(born["birth_date"])), lang)
        subtitle = " · ".join(x for x in (subtitle, day, born.get("birth_time") and str(born["birth_time"])[:5],
                                          born.get("place_name")) if x)  # fmt: skip
    if chart.time_dependent:
        raise HTTPException(422, "birthTimeNeeded")
    with load.render(me.id, client_of(request)):
        return _png(png_of(card_html(lang, title, subtitle, svg=charts_svg.north_chart(data, lang))))
