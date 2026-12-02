"""Cutest Kitten Picture Showdown — make.fun entry.

Writes the entry picture, a tiny cream-and-ginger tabby kitten waving
hello with one raised paw from a sunlit window nook, to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png when set).

Why a copy: the picture is an AI-generated image made for this bounty.
The entrypoint copies the committed entry.png byte for byte, so the
grader's sandbox needs no image library and no font: it only needs the
Python standard library. The copy is verified to be a whole 1024x1024
PNG before it is written out, and the output file is left world-readable
(mode 0644) as the grader collects it as another user.
"""

import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PICTURE_PIXELS = 1024


def png_dimensions(path):
    # Read the IHDR chunk of a PNG with the standard library
    # alone: 8-byte signature, then length, "IHDR", width, height.
    with open(path, "rb") as fh:
        head = fh.read(24)
    if head[:8] != PNG_SIGNATURE or head[12:16] != b"IHDR":
        raise RuntimeError(f"{path} is not a PNG with an IHDR")
    return struct.unpack(">II", head[16:24])


def verify_picture(path):
    # The sealed scorer's gate: a whole PNG, 1024 by 1024 pixels,
    # at most 1 MiB. Fail loudly here instead of shipping an
    # invalid entry to the judge.
    if os.path.getsize(path) > 1048576:
        raise RuntimeError(
            f"picture is {os.path.getsize(path)} bytes, over the 1 MiB gate")
    width, height = png_dimensions(path)
    if (width, height) != (PICTURE_PIXELS, PICTURE_PIXELS):
        raise RuntimeError(
            f"picture is {width}x{height}, not {PICTURE_PIXELS} square")


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    if not os.path.isfile(src):
        raise RuntimeError(f"committed picture missing: {src}")
    verify_picture(src)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != os.path.getsize(src):
        raise RuntimeError("entry.png copy is incomplete")
    with open(src, "rb") as a, open(dst, "rb") as b:
        if a.read() != b.read():
            raise RuntimeError("entry.png copy differs from committed file")
    verify_picture(dst)
    os.chmod(dst, 0o644)
    print("wrote", dst, f"{os.path.getsize(dst)} bytes",
          f"(from committed {os.path.getsize(src)} bytes)")


if __name__ == "__main__":
    main()
