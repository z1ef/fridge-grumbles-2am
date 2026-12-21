# What the Fridge Grumbles at 2 AM — make.fun entry (v3).
#
# The whole joke hangs on one promotion. Somewhere in this
# fridge sits a cheese bought in March, and the fridge has
# started treating him as staff: his name is Greg, his
# tenure is measured against the owner's last relationship
# (he won), and his one duty is deciding, at 2 AM, whether
# the good ham leaves the shelf. A named cheese with seniority
# and a gatekeeping job turns a stock "old food" complaint
# into a ruling from a specific, slightly smug colleague —
# and the ruling is already in force, not promised for later.
#
# Grading channel (program/v1): the grader runs this file
# with stdin closed and reads /output/entry.txt afterwards,
# so nothing here reads stdin or prints the entry. The line
# goes to $MAKEFUN_OUTPUT_DIR/entry.txt, defaulting to
# /output/entry.txt. The output directory itself is never
# chmodded, removed, or renamed — the grader runs as
# uid 65534 against a root-owned /output mount, and touching
# the directory would fail the run. No network, no randomness:
# the bytes are the same on every execution.

import os
import sys

# The entry line, assembled from its three beats so each one
# can be read and weighed on its own: the naming, the tenure
# measured in relationship time, and the 2 AM ruling. Joining
# the parts with single spaces reproduces the line exactly.
# The bounty gate allows 1 to 139 UTF-8 characters of text
# that is not only whitespace; the joined line measures 116
# characters (116 bytes, pure ASCII), leaving 23 characters
# unused. The adjective "good" stays in front of "ham"
# because Greg withholds the best item, not just any ham —
# that one word is what makes his power feel petty and real.
LINE_PARTS = (
    "I named the March cheese Greg.",
    "He's outlasted your last relationship,",
    "so at 2 AM he decides if you get the good ham.",
)
LINE = " ".join(LINE_PARTS)

MAX_CHARS = 139


def check_line(line: str) -> None:
    """Refuse to ship anything the gate would reject."""
    if not line:
        raise ValueError("line is empty")
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"line is {len(line)} characters, over the {MAX_CHARS} limit"
        )
    if not line.strip():
        raise ValueError("line is only whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    # Control characters would survive the character-count gate
    # but garble the judge's copy; reject them so the file the
    # grader reads is exactly the printable line checked here.
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("line contains control characters")


def main() -> int:
    check_line(LINE)

    # An empty or whitespace-only $MAKEFUN_OUTPUT_DIR is treated
    # as unset: it is a mis-set environment, not a request to
    # write nowhere.
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip() or "/output"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.txt")

    # No trailing newline: the file must be exactly the one
    # line, so what the grader reads is what check_line
    # approved, byte for byte.
    data = LINE.encode("utf-8")
    with open(output_path, "wb") as fh:
        fh.write(data)

    # Read the file back and compare it byte for byte with
    # what was meant to land there. If the write came up short
    # or garbled, failing loudly here beats handing the judge
    # a truncated joke with Greg's ruling cut off mid-sentence.
    with open(output_path, "rb") as fh:
        written = fh.read()
    if written != data:
        raise ValueError("entry.txt does not match the line")
    check_line(written.decode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
