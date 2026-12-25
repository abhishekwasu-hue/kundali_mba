"""The checks of an uploaded file, by its content. Nothing of a file is ever logged."""

import json
import logging
import subprocess
import sys
from pathlib import Path

log = logging.getLogger(__name__)
WORKER = Path(__file__).with_name("pdfwork.py")
MAX_FILE = 5 * 1024 * 1024
TIMEOUT = 30
EXTENSIONS = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp", "application/pdf": "pdf"}


class BadFile(Exception):
    pass


def looks_like(data: bytes, kind: str) -> bool:
    """The first bytes must be of the named kind."""
    if kind == "image/webp":
        return data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    start = {"image/png": b"\x89PNG\r\n\x1a\n", "image/jpeg": b"\xff\xd8\xff", "application/pdf": b"%PDF-"}
    return kind in start and data.startswith(start[kind])


def _run(data: bytes, *arguments: str) -> bytes:
    try:
        done = subprocess.run(  # noqa: S603 - our own script, fixed arguments, the file only on stdin
            [sys.executable, "-I", str(WORKER), *arguments], input=data, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, timeout=TIMEOUT, env={},  # a reader's warnings are not collected
        )  # fmt: skip
    except subprocess.TimeoutExpired as error:
        raise BadFile from error
    if done.returncode:
        if done.returncode != 2:
            log.warning("the file reader ended with code %s", done.returncode)
        raise BadFile
    return done.stdout


def inspect(data: bytes, kind: str) -> dict:
    """{"pages": n, "texts": [...]}; BadFile when it is not a readable file of that kind within the limits."""
    if not looks_like(data, kind):
        raise BadFile
    return json.loads(_run(data, "info", kind))


def page_png(data: bytes, number: int) -> bytes:
    return _run(data, "page", str(number))
