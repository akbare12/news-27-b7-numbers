#!/usr/bin/env python3
"""news-image-20261127, trial b7: copy the pre-rendered entry.png to the output dir.
Stdlib only (os / shutil / hashlib / sys) -- the grader runs with no third-party
packages installed, so no PIL, no numpy, nothing beyond the standard library.
The image itself is rendered at build time by gen.py (PIL) and committed as
entry.png beside this file; this program only copies those exact bytes.
Copy rule (proven by b170/b187 failures): use shutil.copyfile straight to the
destination (mode 0644, readable by every user) -- never tempfile.mkstemp() +
os.replace() (mkstemp makes mode 0600, which the scorer cannot read) and never
os.chmod() the output folder or any parent (the grader runs as user `nobody`,
so chmod on a directory it does not own raises PermissionError and fails the
run). chmod here touches ONLY the destination file itself, which is safe.
"""
import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1048576  # 1 MiB cap from RULES.txt
MAX_SIDE = 1024  # at most 1024 by 1024 pixels, from RULES.txt
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    """Read width/height from the PNG IHDR chunk with stdlib struct only."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != PNG_MAGIC:
        return None
    length, ctype = struct.unpack(">I4s", head[8:16])
    if ctype != b"IHDR" or length != 13:
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, "entry.png")
    if not os.path.isfile(src):
        print("missing source image: %s" % src, file=sys.stderr)
        return 1
    size = os.path.getsize(src)
    if size <= 0 or size > MAX_BYTES:
        print("source image size %d out of range (1..%d)" % (size, MAX_BYTES), file=sys.stderr)
        return 1
    with open(src, "rb") as handle:
        magic = handle.read(len(PNG_MAGIC))
    if magic != PNG_MAGIC:
        print("source image is not a PNG (bad magic bytes)", file=sys.stderr)
        return 1
    dims = png_dimensions(src)
    if dims is None:
        print("source image has no readable IHDR chunk", file=sys.stderr)
        return 1
    width, height = dims
    if width <= 0 or height <= 0 or width > MAX_SIDE or height > MAX_SIDE:
        print("source image dimensions %dx%d out of range (1..%d)" % (width, height, MAX_SIDE), file=sys.stderr)
        return 1
    print("source image %dx%d, %d bytes" % (width, height, size))
    expected = sha256_of(src)
    print("source sha256=%s" % expected)
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)
    try:
        os.chmod(dst, 0o644)  # file only -- never chmod the output directory
    except OSError as exc:
        print("warning: could not chmod destination file: %s" % exc, file=sys.stderr)
    got_size = os.path.getsize(dst)
    got = sha256_of(dst)
    if got_size != size or got != expected:
        print("copy verification failed: size %d vs %d, sha %s vs %s" % (got_size, size, got, expected), file=sys.stderr)
        return 1
    print("entry.png %d bytes sha256=%s -> %s" % (got_size, got, dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
