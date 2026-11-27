#!/usr/bin/env python3
"""Meme Sprint 3 entrypoint.

Copies the pre-rendered meme (entry.png, built at build time by draw.py)
into the output directory. Pure Python standard library only: the grading
image has no Pillow and no system fonts, so this program must not import
anything beyond the stdlib.

Usage:
    python3 main.py [OUTPUT_DIR]
    OUTPUT_DIR defaults to the OUTPUT_DIR environment variable, else /output.
"""
import hashlib
import os
import shutil
import struct
import sys

SOURCE_NAME = "entry.png"
MAX_BYTES = 1048576
MAX_SIDE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("error: " + message, file=sys.stderr)
    return 1


def read_png_header(path):
    """Return (width, height) from a PNG file, validating its structure."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file (bad signature)")
    length, tag = struct.unpack(">I4s", head[8:16])
    if tag != b"IHDR" or length != 13:
        raise ValueError("not a PNG file (missing IHDR chunk)")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    if not os.path.isfile(source):
        return fail("missing " + SOURCE_NAME + " next to main.py")

    try:
        width, height = read_png_header(source)
    except (OSError, ValueError) as exc:
        return fail("invalid " + SOURCE_NAME + ": " + str(exc))
    if width > MAX_SIDE or height > MAX_SIDE:
        return fail("image is %dx%d, larger than the %dx%d limit"
                    % (width, height, MAX_SIDE, MAX_SIDE))

    size = os.path.getsize(source)
    if size > MAX_BYTES:
        return fail("image is %d bytes, over the 1 MiB limit" % size)

    digest = hashlib.sha256()
    with open(source, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    sha = digest.hexdigest()

    out_dir = argv[1] if len(argv) > 1 else os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, SOURCE_NAME)
    shutil.copyfile(source, dest)

    # Verify the copy byte for byte before reporting success, and confirm
    # the written file still parses as the same PNG (guards against a
    # partial or truncated write on a flaky filesystem).
    check = hashlib.sha256()
    with open(dest, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            check.update(chunk)
    if check.hexdigest() != sha:
        return fail("copied file failed its SHA-256 check")
    dest_w, dest_h = read_png_header(dest)
    if (dest_w, dest_h) != (width, height):
        return fail("copied file header mismatch: %dx%d, expected %dx%d"
                    % (dest_w, dest_h, width, height))

    print("wrote %s (%dx%d, %d bytes, sha256 %s)" % (dest, width, height, size, sha))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
