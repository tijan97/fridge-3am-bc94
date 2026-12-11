"""The Fridge at 3 A.M. — entrypoint.

Ships the pre-rendered entry.png (drawn by draw_entry.py) to
/output/entry.png using only the standard library, so the grader
needs no imaging packages. The picture: inside a fridge at exactly
3:00, three pickles play poker for a cheese wedge on a cheese-wheel
table — the dealer is cheating, the milk carton stands guard, and
you, the viewer, hold the fourth hand.
"""
import os
import shutil
import struct
import sys
from pathlib import Path


def png_size(path):
    with open(path, "rb") as fh:
        header = fh.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print("entry.png missing beside main.py", file=sys.stderr)
        return 1
    width, height = png_size(source)
    size = source.stat().st_size
    if width > 1024 or height > 1024 or size > 1024 * 1024:
        print(f"entry.png out of gate: {width}x{height}, {size} bytes",
              file=sys.stderr)
        return 1
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR")
                   or os.environ.get("OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(source, dest)
    if dest.stat().st_size != size:
        print("copied entry.png changed size", file=sys.stderr)
        return 1
    print(f"wrote {dest} ({width}x{height}, {size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
