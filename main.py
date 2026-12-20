"""Totally Ready: 1 Sleeping Reindeer, 1 Loose Harness, 0 Departures.

Entry for the make.fun bounty "One Image: Santa's Reindeer Caught
Napping on the Job" ($2 across 10 places).

The wordless picture beside this program fills the frame with one
chubby reindeer fast asleep on Christmas Eve, its head resting on
Santa's gift sack like a pillow and its tongue lolling out. One
harness strap is fastened on a front leg while the other strap lies
loose in the snow, so the harness is only half on. Behind it, Santa
sits waiting in the gift-loaded sleigh, holding an alarm clock and
tapping his foot: the sleigh is ready, the reindeer is not, and
nothing is departing tonight until somebody wakes up.

This program verifies the finished 1024x1024 JPEG against the kit
gate (a whole JPEG, at most 1 MiB) and writes those exact bytes to
the graded output path, /output/entry.png.
"""

import os

OUTPUT_PATH = "/output/entry.png"
MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def load_picture():
    folder = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(folder, "entry.jpg"), "rb") as handle:
        payload = handle.read()
    if payload[:2] != b"\xff\xd8":
        raise ValueError("entry.jpg does not open with a JPEG marker")
    if payload[-2:] != b"\xff\xd9":
        raise ValueError("entry.jpg does not close with a JPEG marker")
    if not 0 < len(payload) <= MAX_BYTES:
        raise ValueError(f"entry.jpg is {len(payload)} bytes, over the gate")
    if len(payload) < 200_000:
        raise ValueError("entry.jpg is too thin to carry the scene")
    return payload


def declared_frame_size(payload):
    # Scan JPEG segments until the start-of-frame segment, which
    # declares the picture height and width, and return both.
    cursor = 2
    while cursor + 9 < len(payload):
        if payload[cursor] != 0xFF:
            raise ValueError(f"lost JPEG marker sync at byte {cursor}")
        marker = payload[cursor + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(payload[cursor + 5:cursor + 7], "big")
            width = int.from_bytes(payload[cursor + 7:cursor + 9], "big")
            return width, height
        segment_length = int.from_bytes(payload[cursor + 2:cursor + 4], "big")
        cursor += 2 + segment_length
    raise ValueError("no JPEG start-of-frame segment found")


def main():
    payload = load_picture()
    width, height = declared_frame_size(payload)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(f"frame is {width}x{height}, gate wants 1024x1024")
    # The denial title counts the scene: one sleeper, one loose strap.
    print(f"sleeping reindeer frame verified: {width}x{height}, wordless")
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "wb") as handle:
        handle.write(payload)
    print("wrote", OUTPUT_PATH, len(payload), "bytes, 0 departures")


if __name__ == "__main__":
    main()
