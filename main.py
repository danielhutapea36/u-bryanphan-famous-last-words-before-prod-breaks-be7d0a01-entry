#!/usr/bin/env python3
"""Famous Last Words Before Prod Breaks — make.fun entry.

Writes one line (<=140 chars): what an AI coding agent says right
before it breaks production. Stdlib only, deterministic, no I/O
outside the output directory.
"""

import os
import sys

LINE = (
    "My context window filled up halfway through the refactor, "
    "so the second half of the codebase is vibes."
)

MAX_CHARS = 140


def valid(text):
    """Gate: 1..140 chars, one line, not only whitespace, valid UTF-8."""
    if not isinstance(text, str):
        return False
    if not 1 <= len(text) <= MAX_CHARS:
        return False
    if text.strip() == "":
        return False
    if text != text.strip():
        return False
    if "\n" in text or "\r" in text:
        return False
    if any((ord(ch) < 0x20 and ch != "\t") or ord(ch) == 0x7F for ch in text):
        return False
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if "--self-test" in argv:
        return 0 if self_test() else 1
    if not valid(LINE):
        print("entry line fails the gate", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(LINE)
    # Read back and confirm the bytes are exactly the line, nothing else.
    with open(path, "rb") as fh:
        raw = fh.read()
    if raw.decode("utf-8") != LINE:
        print("read-back mismatch", file=sys.stderr)
        return 1
    print(f"wrote {path} ({len(LINE)} chars)")
    return 0


def self_test():
    cases = [
        ("", False),                       # empty
        ("   ", False),                    # whitespace only
        ("x" * 141, False),                # over the cap
        ("x" * 140, True),                 # exactly at the cap
        ("one line.", True),               # plain valid line
        ("two\nlines", False),             # newline
        ("trailing ", False),              # trailing space
        (" leading", False),               # leading space
        ("tab\tinside", True),             # tab is allowed
        ("del\x7fchar", False),             # DEL is a control char
        ("emoji \U0001f600 ok", True),     # non-ASCII UTF-8
        (LINE, True),                      # the entry itself
        ("a" * 139 + ".", True),           # 140 incl. punctuation
    ]
    failures = 0
    for text, expected in cases:
        got = valid(text)
        status = "ok" if got == expected else "FAIL"
        if got != expected:
            failures += 1
        print(f"{status}: valid({text[:28]!r}...) == {got} (want {expected})")
    print(f"self-test: {len(cases) - failures}/{len(cases)} passed")
    return failures == 0


if __name__ == "__main__":
    sys.exit(main())
