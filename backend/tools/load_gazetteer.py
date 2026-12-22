"""Load GeoNames data into the places tables. Run once after the database is created.

    python -m backend.tools.load_gazetteer [--data backend/data]

Downloads (CC BY 4.0, https://www.geonames.org): IN.zip, alternatenames/IN.zip, cities15000.zip, admin code files.
"""

import argparse
import io
import re
import urllib.request
import zipfile
from pathlib import Path

from sqlalchemy import delete, insert

from backend.app.db import Place, PlaceName, init_engine
from backend.app.gazetteer import normalise

BASE = "https://download.geonames.org/export/dump/"
FILES = {
    "IN.zip": "IN.zip",
    "alternate_IN.zip": "alternatenames/IN.zip",
    "cities15000.zip": "cities15000.zip",
    "admin1CodesASCII.txt": "admin1CodesASCII.txt",
    "admin2Codes.txt": "admin2Codes.txt",
}
ADMIN_CODES = {"ADM2", "ADM3"}  # districts and talukas
_ADMIN_WORDS = re.compile(r"\s+(division|district|taluka|taluk|tahsil|tehsil|subdivision)$", re.IGNORECASE)


def base_name(name: str) -> str:
    """GeoNames calls some Indian districts "X Division"; users know them as X."""
    return _ADMIN_WORDS.sub("", name)


def populated_places(folder: Path) -> set[tuple[str, str, str]]:
    cols = (x.split("\t") for x in lines(folder / "IN.zip", "IN.txt"))
    return {(normalise(c[1]), c[10], c[11]) for c in cols if c[6] == "P"}


def fetch(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for local, remote in FILES.items():
        if not (folder / local).exists():
            print("downloading", remote)
            with urllib.request.urlopen(BASE + remote, timeout=300) as response:  # noqa: S310
                (folder / local).write_bytes(response.read())


def lines(path: Path, member: str | None = None):
    if member is None:
        yield from path.read_text(encoding="utf-8").splitlines()
        return
    with zipfile.ZipFile(path) as z, z.open(member) as f:
        yield from (x.rstrip("\n") for x in io.TextIOWrapper(f, encoding="utf-8"))


def alternate_names(folder: Path) -> dict[int, dict[str, list[str]]]:
    out: dict[int, dict[str, list[str]]] = {}
    for line in lines(folder / "alternate_IN.zip", "IN.txt"):
        cols = line.split("\t")
        lang, name, preferred = cols[2], cols[3], len(cols) > 4 and cols[4] == "1"
        if lang in ("mr", "hi", "en", ""):
            names = out.setdefault(int(cols[1]), {}).setdefault(lang, [])
            names.insert(0, name) if preferred else names.append(name)
    return out


def records(folder: Path):
    states = {c[0]: c[1] for c in (x.split("\t") for x in lines(folder / "admin1CodesASCII.txt"))}
    districts = {c[0]: c[1] for c in (x.split("\t") for x in lines(folder / "admin2Codes.txt"))}
    alternates = alternate_names(folder)
    seen: set[int] = set()
    towns = populated_places(folder)
    for archive, member, india_only in (("IN.zip", "IN.txt", True), ("cities15000.zip", "cities15000.txt", False)):
        for line in lines(folder / archive, member):
            c = line.split("\t")
            gid, feature_class, code, country = int(c[0]), c[6], c[7], c[8]
            if gid in seen or (india_only and not (feature_class == "P" or code in ADMIN_CODES)):
                continue
            seen.add(gid)
            # a district or taluka record that repeats a town of the same name only adds a duplicate result
            if code in ADMIN_CODES and (normalise(base_name(c[1])), c[10], c[11]) in towns:
                continue
            alt = alternates.get(gid, {})
            place = {
                "id": gid, "name": base_name(c[1]), "country": country,
                "latitude": float(c[4]), "longitude": float(c[5]),
                "population": int(c[14] or 0), "state": states.get(f"{country}.{c[10]}", ""),
                "district": base_name(districts.get(f"{country}.{c[10]}.{c[11]}", "")),
                "name_mr": (alt.get("mr") or [None])[0], "name_hi": (alt.get("hi") or [None])[0],
            }  # fmt: skip
            names = {c[1], c[2], *c[3].split(",")}
            for values in alt.values():
                names.update(values)
            keys = {normalise(n)[:200] for n in names if n and not n.startswith("http")}
            yield place, sorted(k for k in keys if len(k) >= 2)


def load(folder: Path, batch: int = 5000) -> int:
    with init_engine()() as db:
        db.execute(delete(PlaceName))
        db.execute(delete(Place))
        places, names, total = [], [], 0
        for place, keys in records(folder):
            places.append(place)
            names += [{"name_norm": k, "place_id": place["id"]} for k in keys]
            if len(places) >= batch:
                db.execute(insert(Place), places)
                db.execute(insert(PlaceName), names)
                total, places, names = total + len(places), [], []
        if places:
            db.execute(insert(Place), places)
            db.execute(insert(PlaceName), names)
            total += len(places)
        db.commit()
    return total


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, default=Path("backend/data"))
    args = ap.parse_args()
    fetch(args.data)
    print(load(args.data), "places loaded")
