#!/bin/bash
# Usage: build_pdf.sh <file.md> -> writes PDF/<name>.pdf  (Sakal Marathi, 14pt, A4)
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
md="$1"; name="$(basename "${md%.md}")"
mkdir -p "$ROOT/PDF" "$ROOT/tools/html"
python3 "$ROOT/tools/fig.py" "$md" "$ROOT/tools/html/$name.md"
pandoc "$ROOT/tools/html/$name.md" -f markdown+pipe_tables+hard_line_breaks -t html5 -s --metadata title="$name" --css ../style.css -o "$ROOT/tools/html/$name.html"
sed -i 's|<title>|<style>header#title-block-header{display:none}</style><title>|' "$ROOT/tools/html/$name.html"
node "$ROOT/tools/print.js" "$ROOT/tools/html/$name.html" "$ROOT/PDF/$name.pdf"
python3 "$ROOT/tools/blackbg.py" "$ROOT/PDF/$name.pdf"
