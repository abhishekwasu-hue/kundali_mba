"""C3.6: one table of every dated window of C3.1-C3.4 and of the dasha phala, marked opportunity, plan_ahead or
care."""

from engine.complete.context import ChapterContext

ORDER = {"care": 0, "plan_ahead": 1, "opportunity": 2}


def rows(cx: ChapterContext, chapters: list[dict]) -> list[dict]:
    """{start, end, subject, chapter, mark, md, ad, pd, source: "dasha_transit" | "dasha" | "transit"}, in date
    order. The same span of the same subject is listed once. Over `timeline_max_rows`, the weakest and farthest
    opportunity rows go first."""
    care = [p for p in cx.career["dasha"] if p["verdict"] == "care"]
    out: dict[tuple, dict] = {}

    def add(subject: str, chapter_id: str, w: dict, mark: str, source: str) -> None:
        key = (subject, w["start"], w["end"])
        out.setdefault(key, {"start": w["start"], "end": w["end"], "subject": subject, "chapter": chapter_id,
                             "mark": mark, "md": w.get("md"), "ad": w.get("ad"), "pd": w.get("pd") or [],
                             "source": source, "strength": w.get("strength", 0)})  # fmt: skip

    for c in chapters:
        for subject, found in c["windows"].items():
            for w in found:
                mark = w["mark"]
                if mark == "opportunity" and any(p["start"] < w["end"] and p["end"] > w["start"] for p in care):
                    mark = "plan_ahead"
                if subject == "consolidation":
                    subject_name = "saturn" if w["kind"] != "period" else "dasha_phala"
                    add(subject_name, c["id"], w, mark, "transit" if w["kind"] != "period" else "dasha")
                    continue
                source = "dasha_transit" if "double_transit" in w.get("factors", ()) else "dasha"
                add(subject, c["id"], w, mark, source)
    for p in cx.career["dasha"]:
        if p["verdict"] != "mixed" and p["end"] > cx.as_of:
            span = p | {"start": max(p["start"], cx.as_of)}
            add("dasha_phala", "dasha", span, "care" if p["verdict"] == "care" else "opportunity", "dasha")
    found = list(out.values())
    excess = len(found) - cx.cfg["timeline_max_rows"]
    if excess > 0:
        spare = sorted((r for r in found if r["mark"] == "opportunity"),
                       key=lambda r: (r["strength"], -r["start"].toordinal()))  # fmt: skip
        dropped = {id(r) for r in spare[:excess]}
        found = [r for r in found if id(r) not in dropped]
    return sorted(found, key=lambda r: (r["start"], ORDER[r["mark"]], r["subject"]))
