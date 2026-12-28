"""Module K: the public site. Server-rendered pages in three languages with only what the product itself computes
or holds: no scripts, no cookies, no tracking, no outside files. Flag `public_site`; each section also needs the
flag of its module, so that no link leads to an empty page."""

import re
from html import escape
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.requests import Request
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse, RedirectResponse, Response
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup
from sqlalchemy import select

from backend import i18n
from backend.app import free_narrator
from backend.app.config import get_settings
from backend.app.consult.models import Astrologer, AstrologerRate
from backend.app.consult.onboarding import rates_of, untag
from backend.app.db import Place
from backend.app.deps import DB, throttle
from backend.app.flags import feature, flags
from backend.app.free import CONTENT, SLUG, _article, horoscope_facts, panchang_of, today_ist
from backend.app.part1 import panchang_card
from backend.app.partners import marketplace
from backend.app.partners.config import partners_config
from backend.app.partners.models import PartnerArea
from backend.app.partners.service import is_approved
from backend.app.staff import support
from backend.i18n import LANGS
from engine.constants import SIGNS

FOLDER = Path(__file__).resolve().parent / "site_templates"
FONTS = Path(__file__).resolve().parents[1] / "report_templates" / "fonts"
FONT_FILES = ("Mukta-Regular.ttf", "Mukta-Bold.ttf")
SLUG_NAME = re.compile(r"[\w-]{1,100}")
HEADERS = {"Content-Security-Policy": "default-src 'none'; style-src 'self'; font-src 'self'; base-uri 'none'; "
                                      "form-action 'none'; frame-ancestors 'none'"}  # fmt: skip
LEGAL = ("terms", "privacy", "refunds", "astrologer-terms", "disclaimer", "grievance", "contact")
LEGAL_TITLES = ("legal_terms", "legal_privacy", "legal_refunds", "legal_astrologerTerms", "legal_disclaimer",
                "legal_grievance", "legal_contact")  # fmt: skip
CONSULT_FLAGS = ("consult_chat", "consult_voice", "consult_video", "appointments")

def _configured() -> None:
    """In production the address of the site is never taken from the request."""
    if get_settings().production and not get_settings().public_base_url:
        raise HTTPException(503, "somethingWrong")


router = APIRouter(include_in_schema=False, dependencies=[feature("public_site"), Depends(_configured)])
templates = Environment(loader=FileSystemLoader(FOLDER), autoescape=True)


def sections(on: dict[str, bool]) -> list[tuple[str, str]]:
    """(path, title key) of the sections that have something to show."""
    out = [("kundli", "web_kundli", True), ("matching", "web_matching", on.get("matching")),
           ("panchang", "panchang", on.get("panchang")), ("horoscope", "web_horoscope", on.get("horoscope")),
           ("astrologers", "web_astrologers", any(on.get(f) for f in CONSULT_FLAGS)),
           ("learn", "web_learn", on.get("learn")),
           ("nearby", "web_nearby", on.get("area_marketplace")),
           ("join", "web_join", on.get("partner_signup"))]  # fmt: skip
    return [(path, key) for path, key, shown in out if shown]


def _base(request: Request) -> str:
    return (get_settings().public_base_url or str(request.base_url)).rstrip("/")


def render(request: Request, db, lang: str, path: str, title: str, template: str, **values) -> HTMLResponse:
    throttle(request, "site", 1200)
    on = flags(db)
    base = _base(request)

    def t(key: str, **params) -> str:
        text = i18n.t(key, lang)
        for name, value in params.items():
            text = text.replace("{" + name + "}", str(value))
        return text

    tail = f"/{path}" if path else ""
    html = templates.get_template("page.html").render(
        lang=lang, langs=LANGS, path=tail, base=base, canonical=f"{base}/{lang}{tail}", title=title, t=t,
        nav=sections(on), legal=list(zip(LEGAL, LEGAL_TITLES, strict=True)), body=template,
        app_url=get_settings().app_url, plans=on.get("subscriptions", False), num=lambda v: i18n.num(v, lang), **values,
    )  # fmt: skip
    return HTMLResponse(html, headers=HEADERS)


def not_found(path: str, accept: str) -> HTMLResponse | None:
    """A missing page of the site, in the reader's language; None for anything that is not a browser asking."""
    first = path.split("/")[1] if "/" in path else ""
    if path.startswith("/api/") or (first not in LANGS and "text/html" not in accept):
        return None
    wanted = [first] + [part.strip()[:2].lower() for part in accept.split(",")]
    lang = next((w for w in wanted if w in LANGS), "mr")
    html = templates.get_template("not_found.html").render(
        lang=lang, app=i18n.t("appName", lang), message=i18n.t("web_notFound", lang), home=i18n.t("home", lang),
    )  # fmt: skip
    return HTMLResponse(html, 404, headers=HEADERS)


def district_slug(name: str) -> str:
    return "-".join(name.casefold().split())


def _listed(db, role: str) -> list[tuple]:
    """(partner, card areas) of the publicly listed partners approved in a role, with where they serve."""
    areas: dict[str, set] = {}
    for a in db.scalars(select(PartnerArea).where(PartnerArea.role == role)):
        areas.setdefault(a.partner_id, set()).add(a.district)
    return [(p, areas.get(p.id, set())) for p in marketplace.listed_partners(db)
            if is_approved(p, role)]  # fmt: skip


def _district_of(db, slug: str) -> list[str]:
    """The gazetteer's district names behind an address (the same name can exist in two states)."""
    names = db.scalars(select(Place.district).where(Place.country == "IN", Place.district != "").distinct())
    return [n for n in names if district_slug(n) == slug]


DISTRICT_PAGES = {"astrologers": ("astrologer", "web_districtAstrologers"),
                  "purohits": ("purohit", "web_districtPurohits")}  # fmt: skip


def _district_page(request: Request, db, lang: str, kind: str, slug: str) -> HTMLResponse:
    _need(db, "area_marketplace")
    role, title_key = DISTRICT_PAGES[kind]
    names = _district_of(db, slug)
    if not names:
        raise HTTPException(404, "not found")
    words = i18n.strings()[lang]
    people = []
    for partner, served in _listed(db, role):
        if not served.intersection(names):
            continue
        card = marketplace.card(db, partner, lang)  # nothing in a card is a phone number or an address
        people.append({
            "name": card["name"], "years": card["experience_years"], "ai": card["ai"] and role == "astrologer",
            "details": [words.get(f"skill_{s}") or words.get(f"cat_{s}", s) for s in card["skills"]]
            if role == "astrologer" else [],
            "rites": [(r["name"], i18n.num(r["dakshina_paise"] // 100, lang)) for r in card["rites"]]
            if role == "purohit" else [],
            "badges": [words[f"web_badge{b.capitalize()}"] for b in card["badges"]],
            "rating": i18n.num(card["rating"], lang) if card["rating"] else None,
            "count": i18n.num(card["rating_count"], lang),
        })  # fmt: skip
    title = i18n.t(title_key, lang).replace("{district}", names[0])
    return render(request, db, lang, f"{kind}/{slug}", title, "district", people=people,
                  join=flags(db).get("partner_signup"))  # fmt: skip


def markdown(text: str) -> Markup:
    """The little Markdown the learn articles use: headings, paragraphs and lists. Everything is escaped."""
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip().splitlines()
        if lines[0].startswith("#"):
            level = min(len(lines[0]) - len(lines[0].lstrip("#")), 4)
            out.append(f"<h{level}>{escape(lines[0].lstrip('#').strip())}</h{level}>")
            lines = lines[1:]
        if not lines:
            continue
        item = re.match(r"(\d+\.|[-*])\s+", lines[0])
        if item:
            tag = "ol" if item.group(1)[0].isdigit() else "ul"
            items = "".join(f"<li>{escape(re.sub(r'^(\d+\.|[-*])\s+', '', line))}</li>" for line in lines)
            out.append(f"<{tag}>{items}</{tag}>")
        else:
            out.append(f"<p>{escape(' '.join(lines))}</p>")
    return Markup("".join(out))  # noqa: S704 - built from escaped text


def _need(db, *names: str) -> None:
    on = flags(db)
    if not any(on.get(n) for n in names):
        raise HTTPException(404, "featureOff")


def _pages(lang: str) -> APIRouter:
    pages = APIRouter(prefix=f"/{lang}")

    @pages.get("")
    def home(request: Request, db: DB):
        return render(request, db, lang, "", i18n.t("appName", lang), "home")

    @pages.get("/kundli")
    def kundli(request: Request, db: DB):
        return render(request, db, lang, "kundli", i18n.t("web_kundli", lang), "text",
                      text=i18n.t("web_kundliIntro", lang))  # fmt: skip

    @pages.get("/matching")
    def matching(request: Request, db: DB):
        _need(db, "matching")
        return render(request, db, lang, "matching", i18n.t("web_matching", lang), "text",
                      text=i18n.t("web_matchingIntro", lang))  # fmt: skip

    @pages.get("/panchang")
    def today_panchang(request: Request, db: DB):
        _need(db, "panchang")
        day = today_ist()
        card = panchang_card(panchang_of(day, 18.52, 73.86, None), lang, day)
        rows = [("date", card["date"]), ("tithi", f"{card['paksha']} {card['tithi']}"),
                ("nakshatra", card["nakshatra"]), ("yogaName", card["yoga"]), ("karana", card["karana"]),
                ("moonSign", card["moon_sign"]), ("sunrise", card["sunrise"]), ("sunset", card["sunset"])]  # fmt: skip
        return render(request, db, lang, "panchang", i18n.t("web_panchang", lang), "panchang", rows=rows,
                      vara=card["vara"])  # fmt: skip

    @pages.get("/horoscope")
    def horoscope_index(request: Request, db: DB):
        _need(db, "horoscope")
        signs = [(SIGNS[i].lower(), i18n.sign(i, lang)) for i in range(12)]
        return render(request, db, lang, "horoscope", i18n.t("web_horoscope", lang), "signs", signs=signs)

    @pages.get("/horoscope/{sign}")
    def horoscope(request: Request, db: DB, sign: str):
        _need(db, "horoscope")
        slugs = [s.lower() for s in SIGNS]
        if sign not in slugs:
            raise HTTPException(404, "not found")
        number, day = slugs.index(sign), today_ist()
        document, _ = free_narrator.compose_horoscope(horoscope_facts("day", day, number), lang, set())
        title = f"{i18n.sign(number, lang)} · {i18n.fmt_date(day, lang)}"
        return render(request, db, lang, f"horoscope/{sign}", title, "horoscope", document=document)

    @pages.get("/astrologers")
    def astrologers(request: Request, db: DB):
        _need(db, *CONSULT_FLAGS)
        # only those who asked to be listed, with a chat rate as in the app's directory
        priced = select(AstrologerRate.astrologer_id).where(AstrologerRate.type == "chat")
        rows = db.scalars(select(Astrologer)
                          .where(Astrologer.status == "approved", Astrologer.public_listing, Astrologer.id.in_(priced))
                          .order_by(Astrologer.experience_years.desc(), Astrologer.id).limit(100))  # fmt: skip
        people = [
            {"name": a.display_name, "years": a.experience_years,
             "skills": [i18n.strings()[lang].get(f"skill_{s}") or i18n.strings()[lang].get(f"cat_{s}", s)
                        for s in untag(a.skills)],
             "rates": rates_of(db, a.id)} for a in rows
        ]  # fmt: skip
        return render(request, db, lang, "astrologers", i18n.t("web_astrologers", lang), "astrologers", people=people)

    @pages.get("/nearby")
    def nearby(request: Request, db: DB):
        _need(db, "area_marketplace")
        districts = {kind: sorted({(district_slug(d), d) for _, served in _listed(db, role) for d in served})
                     for kind, (role, _) in DISTRICT_PAGES.items()}  # fmt: skip
        return render(request, db, lang, "nearby", i18n.t("web_nearby", lang), "nearby", districts=districts,
                      join=flags(db).get("partner_signup"))  # fmt: skip

    @pages.get("/astrologers/{district}")
    def district_astrologers(request: Request, db: DB, district: str):
        return _district_page(request, db, lang, "astrologers", district)

    @pages.get("/purohits/{district}")
    def district_purohits(request: Request, db: DB, district: str):
        return _district_page(request, db, lang, "purohits", district)

    @pages.get("/join")
    def join(request: Request, db: DB):
        _need(db, "partner_signup")
        cfg = partners_config()
        commission = [(key, i18n.num(f"{cfg['commission_bps'][kind] / 100:g}", lang)) for kind, key in (
            ("session", "web_commissionSession"), ("appointment", "web_commissionAppointment"),
            ("in_person", "web_commissionInPerson"), ("rite", "web_commissionRite"))]  # fmt: skip
        return render(request, db, lang, "join", i18n.t("web_join", lang), "join", benefits=cfg["benefits"],
                      commission=commission)  # fmt: skip

    @pages.get("/learn")
    def learn(request: Request, db: DB):
        _need(db, "learn")
        articles = [_article(db, lang, p) for p in sorted((CONTENT / lang).glob("*.md"))]
        return render(request, db, lang, "learn", i18n.t("web_learn", lang), "articles", articles=articles)

    @pages.get("/learn/{slug}")
    def article(request: Request, db: DB, slug: str):
        _need(db, "learn")
        path = CONTENT / lang / f"{slug}.md"
        if not SLUG.fullmatch(slug) or not path.is_file():
            raise HTTPException(404, "not found")
        found = _article(db, lang, path)
        return render(request, db, lang, f"learn/{slug}", found["title"], "article",
                      article=markdown(found["body"]))  # fmt: skip

    @pages.get("/legal/{page}")
    def legal(request: Request, db: DB, page: str):
        if page not in LEGAL:
            raise HTTPException(404, "not found")
        document = support.legal(page, db, lang)
        return render(request, db, lang, f"legal/{page}", document["title"], "legal", document=document)

    return pages


for _lang in LANGS:
    router.include_router(_pages(_lang))


def _wanted_lang(request: Request) -> str:
    accepted = (part.strip()[:2].lower() for part in request.headers.get("accept-language", "").split(","))
    return next((x for x in accepted if x in LANGS), "mr")


@router.get("/join")
def join_redirect(request: Request):
    return RedirectResponse(f"/{_wanted_lang(request)}/join", 302)


@router.get("/astrologers/{district}")
def astrologers_redirect(request: Request, district: str):
    if not SLUG_NAME.fullmatch(district):
        raise HTTPException(404, "not found")
    return RedirectResponse(f"/{_wanted_lang(request)}/astrologers/{district}", 302)


@router.get("/purohits/{district}")
def purohits_redirect(request: Request, district: str):
    if not SLUG_NAME.fullmatch(district):
        raise HTTPException(404, "not found")
    return RedirectResponse(f"/{_wanted_lang(request)}/purohits/{district}", 302)


@router.get("/site/{name}")
def asset(name: str):
    if name == "site.css":
        return FileResponse(FOLDER / "site.css", media_type="text/css", headers=HEADERS)
    if name in FONT_FILES:
        return FileResponse(FONTS / name, media_type="font/ttf")
    raise HTTPException(404, "not found")


def paths(db) -> list[str]:
    on = flags(db)
    out = [""] + [path for path, _ in sections(on)] + [f"legal/{p}" for p in LEGAL]
    if on.get("horoscope"):
        out += [f"horoscope/{s.lower()}" for s in SIGNS]
    if on.get("learn"):
        out += [f"learn/{p.stem}" for p in sorted((CONTENT / "en").glob("*.md"))]
    if on.get("area_marketplace"):  # only districts that have someone to show
        for kind, (role, _) in DISTRICT_PAGES.items():
            served = set().union(*(areas for _, areas in _listed(db, role)))
            out += [f"{kind}/{district_slug(d)}" for d in sorted(served)]
    return out


@router.get("/sitemap.xml")
def sitemap(request: Request, db: DB):
    base = escape(_base(request))
    urls = []
    for path in paths(db):
        tail = f"/{path}" if path else ""
        links = "".join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{base}/{x}{tail}"/>' for x in LANGS)
        urls += [f"<url><loc>{base}/{lang}{tail}</loc>{links}</url>" for lang in LANGS]
    xml = ('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           f'xmlns:xhtml="http://www.w3.org/1999/xhtml">{"".join(urls)}</urlset>')  # fmt: skip
    return Response(xml, media_type="application/xml")


@router.get("/robots.txt")
def robots(request: Request):
    rules = ["User-agent: *", "Disallow: /api/", "Disallow: /admin", f"Sitemap: {_base(request)}/sitemap.xml"]
    return PlainTextResponse("\n".join(rules) + "\n")
