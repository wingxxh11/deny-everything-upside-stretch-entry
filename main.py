"""Just stretching, honestly.

The cat is rolled upside down across the whole keyboard,
belly up and front paws curled, wearing its widest innocent
eyes for the camera.  One paw never left the keys, and the
monitor behind it glows with the gibberish that paw typed.
The stretch is the alibi; the keyboard is the evidence.

This program ships that single square JPEG beside itself and
copies it, after checking the frame is a whole square JPEG
inside the scorer caps, to /output/entry.png.
"""

import os
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024
FRAME_MARKERS = {0xC0, 0xC1, 0xC2}


def scene_bytes():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "scene.jpg"), "rb") as handle:
        return handle.read()


def jpeg_size(blob):
    """Walk the JPEG segments until the start-of-frame marker."""
    if blob[:2] != b"\xff\xd8":
        raise ValueError("scene.jpg does not start as a JPEG")
    cursor = 2
    while cursor + 4 <= len(blob):
        if blob[cursor] != 0xFF:
            raise ValueError(f"JPEG segment lost sync at {cursor}")
        marker = blob[cursor + 1]
        if marker in FRAME_MARKERS:
            height, width = struct.unpack_from(">HH", blob, cursor + 5)
            return width, height
        (segment_length,) = struct.unpack_from(">H", blob, cursor + 2)
        if segment_length < 2:
            raise ValueError("JPEG segment length below two")
        cursor += 2 + segment_length
    raise ValueError("no JPEG start-of-frame segment found")


def check_scene(blob):
    if not blob:
        raise ValueError("scene.jpg is empty")
    if blob[-2:] != b"\xff\xd9":
        raise ValueError("scene.jpg is missing its JPEG end marker")
    if len(blob) > MAX_BYTES:
        raise ValueError("scene.jpg exceeds the one-mebibyte cap")
    width, height = jpeg_size(blob)
    if not (1 <= width <= MAX_SIDE and 1 <= height <= MAX_SIDE):
        raise ValueError("scene side outside the scorer bounds")
    if width != height:
        raise ValueError("the gag is composed square; keep it square")
    return width, height


def write_entry(blob):
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as handle:
        handle.write(blob)


def describe(width, height, blob):
    share = 100.0 * len(blob) / MAX_BYTES
    return f"{width}x{height}, {len(blob)} bytes ({share:.1f}% of cap)"


def main():
    blob = scene_bytes()
    width, height = check_scene(blob)
    write_entry(blob)
    print(f"entry.png ready: {describe(width, height, blob)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
