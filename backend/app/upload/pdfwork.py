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
import zlib

MAX_PAGES = 10
MAX_PIXELS = 40_000_000
TEXT_PAGES, TEXT_LIMIT = 3, 20_000
RENDER_EDGE = 1600  # pixels of the longer side of a rendered page


def _png_size(data: bytes) -> tuple[int, int]:
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[8:16] != b"\x00\x00\x00\rIHDR" or b"IEND" not in data[33:]:
        raise ValueError("png")
    if zlib.crc32(data[12:29]) != int.from_bytes(data[29:33], "big"):
        raise ValueError("png")
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


def _jpeg_size(data: bytes) -> tuple[int, int]:
    if data[:2] != b"\xff\xd8":
        raise ValueError("jpeg")
    at = 2
    while at + 4 <= len(data) and data[at] == 0xFF:
        marker = data[at + 1]
        if marker == 0xFF:  # padding
            at += 1
            continue
        length = int.from_bytes(data[at + 2 : at + 4], "big")
        if length < 2:
            break
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):  # start of frame: height, then width
            if length < 8 or b"\xff\xda" not in data[at:] or b"\xff\xd9" not in data[at:]:
                break
            return int.from_bytes(data[at + 7 : at + 9], "big"), int.from_bytes(data[at + 5 : at + 7], "big")
        at += 2 + length
    raise ValueError("jpeg")


def _webp_size(data: bytes) -> tuple[int, int]:
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP" or int.from_bytes(data[4:8], "little") + 8 > len(data):
        raise ValueError("webp")
    chunk, body = data[12:16], data[20:30]
    if len(body) == 10:
        if chunk == b"VP8X":
            return int.from_bytes(body[4:7], "little") + 1, int.from_bytes(body[7:10], "little") + 1
        if chunk == b"VP8L" and body[0] == 0x2F:
            bits = int.from_bytes(body[1:5], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        if chunk == b"VP8 " and body[3:6] == b"\x9d\x01\x2a":
            return int.from_bytes(body[6:8], "little") & 0x3FFF, int.from_bytes(body[8:10], "little") & 0x3FFF
    raise ValueError("webp")


SIZES = {"image/png": _png_size, "image/jpeg": _jpeg_size, "image/webp": _webp_size}


def image_info(data: bytes, kind: str) -> dict:
    """The server never decodes a photo: it reads the size from the header and leaves drawing to the reader's device."""
    width, height = SIZES[kind](data)
    if not 0 < width * height <= MAX_PIXELS:
        raise ValueError("size")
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


def _png(width: int, height: int, channels: int, stride: int, pixels: bytes) -> bytes:
    def chunk(kind: bytes, body: bytes) -> bytes:
        return len(body).to_bytes(4, "big") + kind + body + zlib.crc32(kind + body).to_bytes(4, "big")

    rows = b"".join(b"\x00" + pixels[y * stride : y * stride + width * channels] for y in range(height))
    header = width.to_bytes(4, "big") + height.to_bytes(4, "big") + bytes([8, {1: 0, 3: 2, 4: 6}[channels], 0, 0, 0])
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rows, 6)) + chunk(b"IEND", b"")


def render(data: bytes, number: int) -> bytes:
    import pypdfium2 as pdfium

    page = pdfium.PdfDocument(data)[number - 1]
    scale = min(2.0, RENDER_EDGE / max(*page.get_size(), 1))
    bitmap = page.render(scale=scale, rev_byteorder=True)  # RGB order, as PNG wants it
    return _png(bitmap.width, bitmap.height, bitmap.n_channels, bitmap.stride, bytes(bitmap.buffer))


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
