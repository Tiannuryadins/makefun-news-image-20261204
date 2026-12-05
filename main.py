"""Copy the finished poster into the grader's output directory.

The artwork for this entry is rendered ahead of time and stored next to
this script as ``poster.png``. At grading time the only job left is to
place a byte-for-byte copy of that image where the grader expects it,
under the fixed name ``entry.png``.
"""

import os
import shutil
import sys
from pathlib import Path


POSTER_NAME = "poster.png"
OUTPUT_NAME = "entry.png"
OUTPUT_DIR_ENV = "MAKEFUN_OUTPUT_DIR"


def poster_path() -> Path:
    """Return the poster location, anchored to this script's folder."""
    return Path(__file__).resolve().parent / POSTER_NAME


def output_dir() -> Path:
    """Resolve the output folder: env override, else the cwd."""
    configured = os.environ.get(OUTPUT_DIR_ENV, "").strip()
    if configured:
        return Path(configured).expanduser()
    return Path.cwd()


def main() -> int:
    source = poster_path()
    if not source.is_file():
        print(f"error: {POSTER_NAME} not found at {source}", file=sys.stderr)
        return 1

    destination_dir = output_dir()
    try:
        destination_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(
            f"error: cannot create output directory {destination_dir}: {exc}",
            file=sys.stderr,
        )
        return 1

    destination = destination_dir / OUTPUT_NAME
    try:
        shutil.copyfile(source, destination)
    except OSError as exc:
        print(f"error: cannot write {destination}: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
