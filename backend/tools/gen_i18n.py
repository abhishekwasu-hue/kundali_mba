"""Generate backend/i18n/{mr,hi,en}.json and app/lib/l10n/app_{mr,hi,en}.arb from backend/i18n/strings.yaml,
and write the app identity of app/identity.json (ID, display names, web title) into the Android, iOS and web files.

    python backend/tools/gen_i18n.py [--check]
"""

import json
import re
import sys
from html import escape
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
LANGS = ("mr", "hi", "en")


def _replace(path: Path, pattern: str, value: str) -> str:
    text, count = re.subn(pattern, lambda m: m.group(1) + value + m.group(2), path.read_text(encoding="utf-8"))
    if not count:
        raise SystemExit(f"{path}: nothing matches {pattern}")
    return text


def identity_outputs(identity: dict) -> dict[Path, str]:
    """Android reads application_id straight from identity.json (app/android/app/build.gradle.kts)."""
    app_id, names, title = identity["application_id"], identity["display_name"], identity["web_title"]
    if not re.fullmatch(r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+", app_id):
        raise SystemExit(f"application_id is not a valid ID: {app_id}")
    result = {}
    res = ROOT / "app/android/app/src/main/res"
    for folder, lang in (("values", "en"), ("values-mr", "mr"), ("values-hi", "hi")):
        name = escape(names[lang], quote=False).replace("'", "\\'")
        result[res / folder / "strings.xml"] = (
            '<?xml version="1.0" encoding="utf-8"?>\n<!-- GENERATED from app/identity.json -->\n'
            f'<resources>\n    <string name="app_name">{name}</string>\n</resources>\n'
        )
    web = ROOT / "app/web/index.html"
    text = _replace(web, r"(<title>)[^<]*(</title>)", escape(title))
    result[web] = re.sub(r'(apple-mobile-web-app-title" content=")[^"]*', lambda m: m.group(1) + escape(title), text)
    manifest = json.loads((ROOT / "app/web/manifest.json").read_text(encoding="utf-8"))
    manifest["name"] = manifest["short_name"] = title
    result[ROOT / "app/web/manifest.json"] = json.dumps(manifest, ensure_ascii=False, indent=4) + "\n"
    project = ROOT / "app/ios/Runner.xcodeproj/project.pbxproj"
    result[project] = _replace(
        project, r"(PRODUCT_BUNDLE_IDENTIFIER = )[\w.]+?((?:\.RunnerTests)?;)", app_id
    )
    plist = ROOT / "app/ios/Runner/Info.plist"
    result[plist] = _replace(plist, r"(<key>CFBundleDisplayName</key>\s*<string>)[^<]*(</string>)", escape(names["en"]))
    return result


class UniqueKeys(yaml.SafeLoader):
    """A key written twice would silently replace the earlier text, so it stops the run."""

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key, _ in node.value:
            name = self.construct_object(key, deep=deep)
            if name in seen:
                raise SystemExit(f"duplicate key {name} at line {key.start_mark.line + 1}")
            seen.add(name)
        return super().construct_mapping(node, deep=deep)


def load_strings(text: str) -> dict:
    return yaml.load(text, Loader=UniqueKeys)  # noqa: S506 - UniqueKeys is a SafeLoader


def load_sources() -> dict:
    """strings.yaml, then the files of backend/i18n/strings.d in name order; a key may be written only once."""
    folder = ROOT / "backend/i18n"
    source = load_strings((folder / "strings.yaml").read_text(encoding="utf-8"))
    for path in sorted((folder / "strings.d").glob("*.yaml")):
        more = load_strings(path.read_text(encoding="utf-8")) or {}
        if twice := sorted(set(source) & set(more)):
            raise SystemExit(f"{path.name}: already defined: {', '.join(twice)}")
        source |= more
    return source


def outputs() -> dict[Path, str]:
    identity = json.loads((ROOT / "app/identity.json").read_text(encoding="utf-8"))
    source = load_sources()
    if "appName" in source:
        raise SystemExit("appName belongs in app/identity.json, not in strings.yaml")
    source = {"appName": [identity["display_name"][lang] for lang in LANGS], **source}
    result = {}
    for index, lang in enumerate(LANGS):
        plain, arb = {}, {"@@locale": lang}
        for key, values in source.items():
            if len(values) != len(LANGS) or not all(str(v).strip() for v in values):
                raise SystemExit(f"{key}: needs a non-empty value in all of {LANGS}")
            plain[key] = values[index]
            if key.startswith(("adm_", "mail_")):  # read by the admin web app or the server; the app does not ship them
                continue
            arb[key] = values[index]
            if names := re.findall(r"\{(\w+)\}", values[2]):
                if sorted(names) != sorted(re.findall(r"\{(\w+)\}", values[index])):
                    raise SystemExit(f"{key}: placeholders differ in {lang}")
                arb[f"@{key}"] = {"placeholders": {n: {"type": "String"} for n in names}}
        result[ROOT / f"backend/i18n/{lang}.json"] = json.dumps(plain, ensure_ascii=False, indent=1) + "\n"
        result[ROOT / f"app/lib/l10n/app_{lang}.arb"] = json.dumps(arb, ensure_ascii=False, indent=1) + "\n"
    plain_keys = [k for k, v in source.items() if "{" not in v[2] and not k.startswith(("adm_", "mail_"))]
    lines = "".join(f"      '{k}' => l.{k},\n" for k in plain_keys)
    result[ROOT / "app/lib/generated/strings.g.dart"] = (
        "// GENERATED by backend/tools/gen_i18n.py. Do not edit by hand.\n// dart format off\n"
        "import '../l10n/gen/app_localizations.dart';\n\n"
        "/// UI string for a key that arrives as data (server message codes, option ids).\n"
        "String lookup(AppLocalizations l, String key) => switch (key) {\n"
        f"{lines}      _ => l.somethingWrong,\n    }};\n"
    )
    result[ROOT / "app/lib/generated/identity.g.dart"] = (
        "// GENERATED from app/identity.json by backend/tools/gen_i18n.py. Do not edit by hand.\n"
        f"const webTitle = {json.dumps(identity['web_title'], ensure_ascii=False)};\n"
        f"const companyName = {json.dumps(identity['company_name'], ensure_ascii=False)};\n"
    )
    return result | identity_outputs(identity)


def main() -> int:
    check = "--check" in sys.argv
    stale = [p for p, text in outputs().items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    for path in stale:
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(outputs()[path], encoding="utf-8")
        print(("out of date: " if check else "wrote ") + str(path.relative_to(ROOT)))
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
