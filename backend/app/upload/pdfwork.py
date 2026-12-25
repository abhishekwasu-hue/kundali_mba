"""Opens an uploaded file in a process of its own, with a memory and CPU limit and no environment: a malformed or
hostile file can then take down only this process. The file comes on stdin, the answer goes to stdout.

    python pdfwork.py info <content type>     -> JSON {"pages": n, "texts": [...]}
    python pdfwork.py page <number from 1>    -> PNG of that page of a PDF

Run as a script, so it imports nothing of this product. Exit code 2 = the file is refused."""

import contextlib
import io
import json
import resource
import sys

MAX_PAGES = 10
MAX_PIXELS = 40_000_000
TEXT_PAGES, TEXT_LIMIT = 3, 20_000
RENDER_EDGE = 1600  # pixels of the longer side of a rendered page
FORMATS = {"image/png": "PNG", "image/jpeg": "JPEG", "image/webp": "WEBP"}


def image_info(data: bytes, kind: str) -> dict:
    from PIL import Image

    with Image.open(io.BytesIO(data), formats=[FORMATS[kind]]) as image:
        width, height = image.size
        if not 0 < width * height <= MAX_PIXELS:
            raise ValueError("size")
        image.verify()
    return {"pages": 1, "texts": []}


def pdf_info(data: bytes) -> dict:
    import pypdfium2 as pdfium

    document = pdfium.PdfDocument(data)  # raises for a damaged or password-protected file
    pages = len(document)
    if not 1 <= pages <= MAX_PAGES:
        raise ValueError("pages")
    # two readers of the text layer: one keeps Devanagari words whole, the other keeps every letter
    texts = []
    with contextlib.suppress(Exception):  # a text layer that cannot be read only means nothing is filled in
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        texts.append("\n".join(reader.pages[i].extract_text() for i in range(min(pages, TEXT_PAGES))))
    with contextlib.suppress(Exception):
        texts.append("\n".join(document[i].get_textpage().get_text_bounded() for i in range(min(pages, TEXT_PAGES))))
    return {"pages": pages, "texts": [t[:TEXT_LIMIT] for t in texts]}


def render(data: bytes, number: int) -> bytes:
    import pypdfium2 as pdfium

    page = pdfium.PdfDocument(data)[number - 1]
    scale = min(2.0, RENDER_EDGE / max(*page.get_size(), 1))
    out = io.BytesIO()
    page.render(scale=scale).to_pil().save(out, "PNG")
    return out.getvalue()


def main() -> int:
    resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
    resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
    resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))  # it answers on its pipe and writes no file
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))  # a crash leaves no copy of the file on disk
    data = sys.stdin.buffer.read()
    try:
        if sys.argv[1] == "page":
            sys.stdout.buffer.write(render(data, int(sys.argv[2])))
        else:
            kind = sys.argv[2]
            sys.stdout.write(json.dumps(pdf_info(data) if kind == "application/pdf" else image_info(data, kind)))
    except Exception:  # noqa: BLE001 - whatever is wrong with it, the file is refused; nothing of it is printed
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
