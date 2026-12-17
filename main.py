#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard (make.fun program/v1).

The entry image is pre-rendered and committed as assets/entry.png.
This program only copies it to /output/entry.png using the standard
library, so it runs on the grader's Python 3.13 with no Pillow and no
network access.
"""

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "assets" / "entry.png"
DST = Path("/output") / "entry.png"


def main() -> None:
    if not SRC.is_file():
        raise FileNotFoundError(f"missing committed image: {SRC}")
    if SRC.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"committed image is not a PNG: {SRC}")
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SRC, DST)
    print(f"wrote {DST} ({DST.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
