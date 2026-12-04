#!/usr/bin/env python3
"""news-image-20261204 entrypoint.

Standard library only: no third-party imports, because the make.fun
grader runs this file with the stdlib alone and installs nothing.

The poster is already rendered at build time by render_poster.py
(image library, run locally) and ships next to this script as poster.png.
This entrypoint only places a byte-identical copy of that poster at
the location the harness expects: $MAKEFUN_OUTPUT_DIR/entry.png.
When the harness variable is absent it falls back to an "output"
folder beside this file, so the entry still runs standalone.
"""

import hashlib
import os
import shutil
from pathlib import Path


POSTER_NAME = "poster.png"
ENTRY_NAME = "entry.png"
FALLBACK_DIR = "output"


def here() -> Path:
    """Folder holding this script (and the poster next to it)."""
    return Path(__file__).resolve().parent


def output_folder() -> Path:
    """Where entry.png should land.

    Prefer the harness-provided output directory; otherwise use a
    local "output" directory beside the script.
    """
    harness = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if harness:
        return Path(harness)
    return here() / FALLBACK_DIR


def sha256_of(path: Path) -> str:
    """SHA-256 hex digest of a file, streamed in chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    poster = here() / POSTER_NAME
    if not poster.is_file():
        raise SystemExit(f"missing poster next to main.py: {poster}")
    entry = output_folder() / ENTRY_NAME
    entry.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(poster, entry)
    print(f"entry.png: {entry.stat().st_size} bytes")
    print(f"sha256: {sha256_of(entry)}")


if __name__ == "__main__":
    main()
