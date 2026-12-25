"""The PDF of a reading made from signs."""

from markupsafe import Markup

from backend import i18n
from backend.app import charts_svg
from backend.app.pdf import _environment, _font_css, _plain_dashes, html_to_pdf


def render_reading_html(data: dict, theme: str = "light") -> str:
    lang = data["lang"]

    def t(key: str, **values) -> str:
        text = i18n.t(key, lang)
        for k, v in values.items():
            text = text.replace("{" + k + "}", str(v))
        return text

    html = _environment().get_template("signs.html").render(
        lang=lang, theme=theme, font_css=Markup(_font_css()), name=data["name"], sections=data["sections"], t=t,  # noqa: S704
        chart=Markup(charts_svg.north_chart(data["chart"], lang)),  # noqa: S704
    )  # fmt: skip
    return _plain_dashes(html, lang)


def render_reading_pdf(data: dict, theme: str = "light") -> bytes:
    return html_to_pdf(render_reading_html(data, theme))
