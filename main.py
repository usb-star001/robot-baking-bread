#!/usr/bin/env python3
"""Entry program for the make.fun bounty "One Image: A Friendly Robot
Trying to Bake Bread".

Writes the entry picture (a tiny, earnest, flour-dusted kitchen robot
proudly holding a hilariously lopsided sourdough loaf) to
/output/entry.png. The picture ships in this repository as loaf.jpg
(a 1024x1024 JPEG); this program copies it to the output path the
grader reads. Standard library only, no network.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576  # the gate's 1 MiB cap
EXPECTED_SIZE = (1024, 1024)


def find_source() -> str:
    """Locate the shipped picture beside this program (or in the cwd)."""
    for base in (HERE, os.getcwd()):
        candidate = os.path.join(base, "loaf.jpg")
        if os.path.isfile(candidate):
            return candidate
    return os.path.join(HERE, "loaf.jpg")


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG segment")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/SOF1/SOF2 carry the size
            height = int.from_bytes(data[pos + 5 : pos + 7], "big")
            width = int.from_bytes(data[pos + 7 : pos + 9], "big")
            return width, height
        length = int.from_bytes(data[pos + 2 : pos + 4], "big")
        pos += 2 + length
    raise ValueError("no JPEG start-of-frame segment found")


def main() -> int:
    source = find_source()
    if not os.path.isfile(source):
        print(f"missing entry image: {source}", file=sys.stderr)
        return 1
    with open(source, "rb") as fh:
        data = fh.read()
    # Self-check against the gate before writing: whole JPEG, 1024x1024,
    # at most 1 MiB. A bad asset fails here instead of at grading.
    try:
        size = jpeg_dimensions(data)
    except ValueError as exc:
        print(f"entry image rejected: {exc}", file=sys.stderr)
        return 1
    if size != EXPECTED_SIZE:
        print(f"entry image is {size}, expected {EXPECTED_SIZE}", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"entry image is {len(data)} bytes, over the 1 MiB cap", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    shutil.copyfile(source, OUTPUT)
    print(f"wrote {OUTPUT} ({len(data)} bytes, {size[0]}x{size[1]} JPEG)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
