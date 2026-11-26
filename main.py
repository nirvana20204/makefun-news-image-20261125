#!/usr/bin/env python3
"""make.fun entry: "Sum up 25 November's world news in one image" (v2).

The front page is pre-rendered and shipped with this repository as
entry.png. All this program does is copy that file into the output
directory the grader points at.

That is deliberate: a fixed file copy is deterministic by construction.
No clock reads, no random numbers, no network, no environment-dependent
behaviour. It writes exactly one file and exits 0.
"""
import os
import sys
from pathlib import Path

IMAGE_NAME = "entry.png"


def run() -> int:
    here = Path(__file__).resolve().parent
    source = here / IMAGE_NAME
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / IMAGE_NAME
    target.write_bytes(source.read_bytes())
    return 0


if __name__ == "__main__":
    sys.exit(run())
