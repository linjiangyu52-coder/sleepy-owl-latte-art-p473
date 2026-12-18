"""Sleepy owl barista entry: write the picture to /output/entry.png.

The artwork ships beside this file as owl.jpg: a 1024x1024 picture of
a tiny, sleepy owl barista in a cafe apron, one eye half-shut, pouring
steamed milk into a big ceramic mug whose foam heart came out
hilariously crooked -- one lobe puffy, the other squished, the whole
heart tipping sideways with a trailing foam blob.

The competition gate accepts a whole PNG or JPEG of at most 1 MiB at
/output/entry.png. This program validates the shipped bytes against
that gate (format magic and size cap) and then writes them out
atomically, so a partial file can never be graded.
"""

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "owl.jpg")
DESTINATION = "/output/entry.png"
MAX_BYTES = 1_048_576  # the gate's 1 MiB cap

JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def load_artwork(path: str) -> bytes:
    """Read the shipped picture and hold it to the gate's shape."""
    with open(path, "rb") as handle:
        data = handle.read()
    if not data:
        raise ValueError("artwork file is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"artwork is {len(data)} bytes, over the 1 MiB gate")
    if not (data.startswith(JPEG_MAGIC) or data.startswith(PNG_MAGIC)):
        raise ValueError("artwork is neither a JPEG nor a PNG")
    return data


def write_atomically(path: str, data: bytes) -> None:
    """Write via a sibling temp file so the destination is never torn."""
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    temp_path = os.path.join(directory, ".entry.png.tmp")
    with open(temp_path, "wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp_path, path)


def main() -> int:
    try:
        data = load_artwork(SOURCE)
    except (OSError, ValueError) as error:
        print(f"cannot enter artwork: {error}", file=sys.stderr)
        return 1
    write_atomically(DESTINATION, data)
    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {DESTINATION}: {len(data)} bytes, sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
