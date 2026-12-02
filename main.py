"""Cutest Kitten Picture Showdown — make.fun entry.

Writes the AI-generated kitten picture (kitten.png, sitting beside
this script) to /output/entry.png, then validates the written file
against the competition gate: a whole PNG, at most 1 MiB (1,048,576
bytes) and at most 1024x1024 pixels.

Stdlib only, no network, no secrets.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "kitten.png")
DST = "/output/entry.png"

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    """Return (width, height) of a PNG file, raising ValueError if it
    is not a whole PNG with a readable IHDR chunk."""
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file (bad signature)")
    # IHDR: length (4) + type "IHDR" (4) + width (4) + height (4).
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file (missing IHDR chunk)")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def validate(path):
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(
            "output too large: %d bytes exceeds %d bytes" % (size, MAX_BYTES)
        )
    width, height = png_dimensions(path)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(
            "output too large: %dx%d exceeds %dx%d"
            % (width, height, MAX_DIM, MAX_DIM)
        )
    return size, width, height


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if not os.path.isfile(SRC):
        print("error: kitten.png is missing next to main.py (%s)" % SRC,
              file=sys.stderr)
        print("Place the entry image beside main.py and run again.",
              file=sys.stderr)
        sys.exit(1)

    # The source must itself already satisfy the gate; copying a file
    # that fails it would only produce an entry the scorer refuses.
    src_size, src_w, src_h = validate(SRC)
    print("source ok: kitten.png (%d bytes, %dx%d PNG, sha256 %s)"
          % (src_size, src_w, src_h, sha256_file(SRC)))

    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SRC, DST)

    # The copy must be byte-identical to the source: a partial or
    # altered copy is not the picture that was graded locally.
    if sha256_file(DST) != sha256_file(SRC):
        print("error: /output/entry.png differs from kitten.png",
              file=sys.stderr)
        sys.exit(1)

    size, width, height = validate(DST)
    print("wrote %s (%d bytes, %dx%d PNG)" % (DST, size, width, height))
    print("gate check passed: valid PNG, <= 1 MiB, <= 1024x1024")


if __name__ == "__main__":
    main()
