"""Fail when an AGPL library (Swiss Ephemeris bindings or PyJHora) is imported or listed as a production dependency.

They are allowed only in tests/ and tools/, as offline oracles."""

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BANNED_MODULES = {"jhora", "swisseph", "flatlib", "kerykeion"}
BANNED_PACKAGES = r"^[\s\"']*(pyjhora|pyswisseph|flatlib|kerykeion)"


def offenders(root: Path) -> list[str]:
    bad = []
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if {"tests", "tools"} & set(rel.parts[:-1]) or any(p.startswith(".") or p == "build" for p in rel.parts):
            continue
        if path.suffix == ".py" and path.is_file():
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom):
                    names = [node.module or ""]
                elif isinstance(node, ast.Call) and node.args:
                    func = getattr(node.func, "attr", getattr(node.func, "id", ""))
                    if func in ("import_module", "__import__") and isinstance(node.args[0], ast.Constant):
                        names = [str(node.args[0].value)]
                bad += [f"{rel}:{node.lineno}" for n in names if n.split(".")[0] in BANNED_MODULES]
        elif re.fullmatch(r"requirements.*\.txt|pyproject\.toml|Dockerfile", path.name):
            if path.name == "requirements-dev.txt":
                continue
            text = path.read_text(encoding="utf-8")
            if (
                re.search(BANNED_PACKAGES, text, re.I | re.M)
                or "requirements-dev" in text
                and path.name == "Dockerfile"
            ):
                bad.append(str(rel))
    return bad


if __name__ == "__main__":
    found = offenders(ROOT)
    for item in found:
        print(f"AGPL dependency outside tests/ and tools/: {item}")
    sys.exit(1 if found else 0)
