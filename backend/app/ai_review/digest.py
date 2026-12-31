"""What the reviewer is given: the report's own sentences, each once and numbered, without anything that identifies the
reader, and an outline of what was calculated. Tables, charts, sources and labels stay here: they cost and say nothing
about the text."""

import re
from dataclasses import dataclass, field

from backend.narrator.redact import Private, plain, redact

# the fields that hold sentences, in every report format
PROSE = {"text", "what", "why", "daily", "reduces", "improves", "closing", "net", "detail", "intro", "actions", "notes"}
SKIP = {"source", "rule_ids", "factor_id", "id", "chart", "charts", "rows", "points", "birth", "name", "own_words"}
MIN_CHARS = 25


_DATE = re.compile(r"(?<![\d०-९])[\d०-९]{1,2}-[\d०-९]{1,2}-[\d०-९]{4}(?![\d०-९])")


def cover(text: str, private: Private, own: tuple[str, ...] = ()) -> str:
    """The text without the reader's name, birth and contact details. The calculated dates of periods stay, as the
    reviewer must compare them; in what the reader typed every date goes."""
    if any(w and w in text for w in own):
        return redact(text, private)
    born = private.birth_date and private.birth_date.strftime("%d-%m-%Y")
    kept: list[str] = []

    def keep(found: re.Match) -> str:
        if plain(found[0]) == born:
            return found[0]
        kept.append(found[0])
        return f"\ue000{chr(0xE100 + len(kept) - 1)}\ue000"  # private-use characters: no rule of redact sees them

    hidden = redact(_DATE.sub(keep, text), private)
    return re.sub(r"\ue000(.)\ue000", lambda m: kept[ord(m[1]) - 0xE100], hidden)


@dataclass
class Line:
    number: int
    text: str  # as printed
    sent: str  # as the reviewer sees it
    paths: list[tuple] = field(default_factory=list)  # every place it is printed

    @property
    def editable(self) -> bool:
        return self.sent == self.text


@dataclass
class Digest:
    lines: list[Line]
    chunks: list[str]  # the <text> of each request
    outline: str


def get_at(document, path: tuple):
    for step in path:
        document = document[step]
    return document


def set_at(document, path: tuple, value: str) -> None:
    get_at(document, path[:-1])[path[-1]] = value


def _title(node: dict, private: Private, own: tuple[str, ...]) -> str:
    title = node.get("title") or node.get("heading") or node.get("caption") or ""
    return cover(" ".join(title.split()), private, own) if isinstance(title, str) else ""


def digest(document: dict, private: Private, own: tuple[str, ...] = (), chunk_chars: int = 60_000) -> Digest:
    lines: dict[str, Line] = {}
    parts: list[tuple[str, list[str]]] = [("", [])]  # (section title, its rows)
    outline: list[str] = []

    def add(text: str, path: tuple) -> None:
        if len(text) < MIN_CHARS or not re.search(r"\s", text.strip()):
            return
        if text in lines:
            lines[text].paths.append(path)
            return
        line = Line(len(lines) + 1, text, cover(text, private, own), [path])
        lines[text] = line
        parts[-1][1].append(f"{line.number}|{' '.join(line.sent.split())}")

    def walk(node, path: tuple, prose: bool, top: bool) -> None:
        if isinstance(node, str):
            if prose:
                add(node, path)
        elif isinstance(node, list):
            for i, item in enumerate(node):
                walk(item, (*path, i), prose, top)
        elif isinstance(node, dict):
            title = _title(node, private, own)
            if top and title:
                parts.append((title, []))
                outline.append(f"# {title}")
            elif title:
                parts[-1][1].append(f"## {title}")
            verdict = node.get("label") or node.get("status") or node.get("verdict") or node.get("tone")
            if title and not top and isinstance(verdict, str) and verdict:
                outline.append(f"- {title} [{verdict}]")
            for key, value in node.items():
                if key not in SKIP:
                    walk(value, (*path, key), key in PROSE, False)

    for key, value in document.items():
        if key not in SKIP:
            walk(value, (key,), key in PROSE, key == "sections")
    chunks, current = [], ""
    for title, rows in parts:
        text = "\n".join(([f"# {title}"] if title else []) + _with_lines(rows))
        if not re.search(r"^\d+\|", text, re.M):
            continue
        if current and len(current) + len(text) > chunk_chars:
            chunks.append(current)
            current = ""
        current += ("\n" if current else "") + text
    if current:
        chunks.append(current)
    return Digest(list(lines.values()), chunks, "\n".join(outline))


def _with_lines(rows: list[str]) -> list[str]:
    """Without the topics under which nothing new is printed."""
    return [r for i, r in enumerate(rows)
            if not r.startswith("## ") or (i + 1 < len(rows) and not rows[i + 1].startswith("## "))]  # fmt: skip
