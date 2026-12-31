"""Which chart conditions and classical rules each printed sentence rests on (change order 11, S10).

A writer registers every piece of text it composes; `find` then answers for a printed sentence, which may be the
registered one with a connector, a lead or a following clause added to it.
"""

import re

SENTENCE = re.compile(r"(?<=[.।!?])(?:\s+|$)")


def sentences(text: str) -> list[str]:
    return [s for s in SENTENCE.split(text.strip()) if s]


def _key(text: str) -> str:
    return " ".join(text.casefold().split()).rstrip(".।")


class Trace:
    def __init__(self) -> None:
        self.parts: dict[str, tuple[list[str], list[str]]] = {}

    def add(self, text: str, conditions, rules=()) -> str:
        """Registers the sentences of `text` and returns it unchanged."""
        for one in sentences(text):
            conds, ids = self.parts.setdefault(_key(one), ([], []))
            conds += [c for c in conditions if c not in conds]
            ids += [r for r in rules if r not in ids]
        return text

    def follow(self, before: str, after: str) -> None:
        """A sentence said in the reader's words (backend/audience.py) rests on what it rested on before."""
        found = next((x for x in map(self.find, sentences(before)) if x), None)
        for one in sentences(after):
            if found and not self.find(one):
                self.add(one, *found)

    def find(self, sentence: str) -> tuple[list[str], list[str]] | None:
        key = _key(sentence)
        if hit := self.parts.get(key):
            return hit if hit[0] else None
        # a lead or a connector was added in front, or a clause behind: the longest registered part of it
        inside = [k for k in self.parts if len(k) > 12 and k in key]
        if inside:
            hit = self.parts[max(inside, key=len)]
            return hit if hit[0] else None
        return None
