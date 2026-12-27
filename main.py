#!/usr/bin/env python3
"""Balanced brackets checker (program/v1).

Reads the single /input/<id>.in file and writes /output/<id>.out with one
lowercase ``true``/``false`` verdict per input line, saying whether the
brackets on that line are balanced.

Everything is done at byte level: the six bracket characters and LF are
ASCII, and UTF-8 multibyte sequences never contain ASCII bytes, so scanning
raw bytes is exact for any UTF-8 content (emoji, BOM, NUL, exotic
separators are all ordinary content). Only ``( ) [ ] { }`` count, wherever
they stand -- quotes, backslashes and comments have no special meaning.
"""

import os

# Matching closer for each opener byte.
_MATCH = {0x28: 0x29, 0x5B: 0x5D, 0x7B: 0x7D}  # ( -> ), [ -> ], { -> }

# Every byte except the six brackets. Deleting these with bytes.translate
# runs in C, so lines full of ordinary text (up to 1 MB each, 12 MB total)
# shrink to just their brackets before the Python-level stack scan. The
# scan itself is iterative, so nesting 10,800 deep is fine.
_NON_BRACKETS = bytes(b for b in range(256) if b not in b"()[]{}")


def line_balanced(line: bytes) -> bool:
    """Return True when the brackets in *line* nest and close correctly."""
    stack = []
    append = stack.append
    pop = stack.pop
    for byte in line.translate(None, _NON_BRACKETS):
        closer = _MATCH.get(byte)
        if closer is not None:
            append(closer)
        elif not stack or pop() != byte:
            return False
    return not stack


def solve(data: bytes) -> bytes:
    """Map the whole input file content to the whole output content.

    Lines are separated by single LFs and the file ends with one trailing
    LF terminating the last line. A last line that is empty therefore shows
    up as two LFs at the end of the file, and must still get a verdict.
    """
    lines = data.split(b"\n")
    if data.endswith(b"\n"):
        # The split artifact after the terminating LF is not a line; drop
        # only that one piece so a genuinely empty last line survives.
        lines.pop()
    verdicts = [b"true" if line_balanced(line) else b"false" for line in lines]
    return b"\n".join(verdicts) + b"\n"


def main() -> None:
    names = sorted(
        name
        for name in os.listdir("/input")
        if name.endswith(".in") and os.path.isfile(os.path.join("/input", name))
    )
    if len(names) != 1:
        raise SystemExit(f"expected exactly one .in file in /input, found {names}")
    name = names[0]
    with open(os.path.join("/input", name), "rb") as handle:
        data = handle.read()
    os.makedirs("/output", exist_ok=True)
    out_name = name[: -len(".in")] + ".out"
    with open(os.path.join("/output", out_name), "wb") as handle:
        handle.write(solve(data))


if __name__ == "__main__":
    main()
