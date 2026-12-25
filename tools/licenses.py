"""Inventory of production dependencies and their licences, read from the installed packages.

    python tools/licenses.py --check    # fails if a production Python package is GPL/AGPL or of unknown licence
    python tools/licenses.py --write    # rewrites docs/LICENSES_INVENTORY.md (run `flutter pub get` first)

Python: everything the two requirements files pull in. Dart: every hosted package of app/pubspec.lock (development
packages included, marked), the licence recognised from the text of its LICENSE file. docs/LICENSES.md holds the
reasoning; this file holds the list. Native Android libraries that plugins download through Gradle are not listed.
"""

import re
import sys
from importlib.metadata import PackageNotFoundError, distribution
from pathlib import Path

import yaml
from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "LICENSES_INVENTORY.md"
FORBIDDEN = re.compile(r"(?<![L])\bA?GPL|GNU (Affero )?General Public", re.IGNORECASE)


def requirements(path: Path) -> list[Requirement]:
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split("#")[0].strip()
        if line.startswith("-c "):  # pinned versions: what is installed is read below anyway
            continue
        if line.startswith("-r "):
            out += requirements((path.parent / line[3:].strip()).resolve())
        elif line:
            out.append(Requirement(line))
    return out


def python_closure() -> dict[str, tuple[str, str]]:
    todo, seen, out = requirements(ROOT / "backend" / "requirements.txt"), set(), {}
    while todo:
        wanted = todo.pop()
        key = (wanted.name.lower(), tuple(sorted(wanted.extras)))
        if key in seen:
            continue
        seen.add(key)
        try:
            d = distribution(wanted.name)
        except PackageNotFoundError:
            out[wanted.name.lower()] = ("?", "not installed")
            continue
        m = d.metadata
        classifiers = [c.split(" :: ")[-1] for c in m.get_all("Classifier", []) if c.startswith("License ::")]
        text = (m.get("License") or "").strip()
        licence = m.get("License-Expression") or ", ".join(classifiers) or (text.splitlines()[0][:80] if text else "")
        out[m["Name"].lower()] = (d.version, licence or "UNKNOWN")
        for line in d.requires or []:
            need = Requirement(line)
            if need.marker is None or any(need.marker.evaluate({"extra": e}) for e in wanted.extras or {""}):
                todo.append(need)
    return out


def recognise(text: str) -> str:
    flat = " ".join(text.split())
    if "Apache License" in flat:
        return "Apache-2.0"
    if "Mozilla Public License" in flat:
        return "MPL-2.0"
    if FORBIDDEN.search(flat):
        return "GPL (check)"
    if "Redistribution and use in source and binary forms" in flat:
        return "BSD-3-Clause" if "Neither the name" in flat else "BSD-2-Clause"
    if "Permission is hereby granted, free of charge" in flat:
        return "MIT"
    return "UNKNOWN"


def dart() -> dict[str, tuple[str, str]]:
    lock = yaml.safe_load((ROOT / "app" / "pubspec.lock").read_text(encoding="utf-8"))["packages"]
    cache = Path.home() / ".pub-cache" / "hosted" / "pub.dev"
    out = {}
    for name, info in lock.items():
        if info["source"] != "hosted":
            continue
        files = list((cache / f"{name}-{info['version']}").glob("LICENSE*"))
        licence = recognise(files[0].read_text(encoding="utf-8", errors="replace")) if files else "NO LICENSE FILE"
        out[name] = (info["version"], licence + (" (development only)" if info["dependency"] == "direct dev" else ""))
    return out


def table(title: str, rows: dict) -> str:
    body = "".join(f"| {name} | {version} | {licence} |\n" for name, (version, licence) in sorted(rows.items()))
    return f"## {title} ({len(rows)})\n\n| Package | Version | Licence |\n|---|---|---|\n{body}\n"


def main() -> int:
    python = python_closure()
    bad = {n: v for n, v in python.items() if FORBIDDEN.search(v[1]) or v[1] in ("UNKNOWN", "not installed")}
    print(f"{len(python)} production Python packages; to look at: {bad or 'none'}")
    if "--write" in sys.argv:
        head = "# Dependency inventory\n\nWritten by `python tools/licenses.py --write`; do not edit by hand.\n\n"
        OUT.write_text(head + table("Python (production)", python) + table("Dart and Flutter", dart()),
                       encoding="utf-8")  # fmt: skip
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
