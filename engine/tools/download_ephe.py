"""Download the NASA JPL DE440s ephemeris into engine/ephe. This is a setup script: the engine itself never uses the
network."""

import hashlib
import os
import sys
import urllib.request
from pathlib import Path

URL = "https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp"
SHA256 = "c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    folder = Path(os.environ.get("EPHE_PATH") or Path(__file__).parents[1] / "ephe")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "de440s.bsp"
    if path.exists() and digest(path) == SHA256:
        print("de440s.bsp already present")
        return 0
    partial = path.with_suffix(".part")
    with urllib.request.urlopen(URL, timeout=120) as response, partial.open("wb") as out:  # noqa: S310
        while block := response.read(1 << 20):
            out.write(block)
    if digest(partial) != SHA256:
        partial.unlink()
        print("checksum mismatch: file not installed")
        return 1
    partial.replace(path)
    print("downloaded de440s.bsp")
    return 0


if __name__ == "__main__":
    sys.exit(main())
