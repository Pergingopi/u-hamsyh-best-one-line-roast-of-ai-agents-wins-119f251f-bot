"""Roast bot for the "Best One-Line Roast of AI Agents Wins" bounty.

The program assembles a single roast sentence from three fragments, checks
it against the bounty gates (at most 160 characters, exactly one
sentence), and publishes it as ``entry.txt`` in the output directory
passed as the first argument (``/output`` when omitted).

The joke targets the gap between the pitch and the product: the agent
marketed as an autonomous digital employee turns out to spend its whole
working day asking the human for the password, the context, and
permission to do the job it was supposedly hired to do.
"""

from __future__ import annotations

import os
import re
import sys

# The roast, kept as fragments so the sentence is assembled at runtime.
FRAGMENTS = (
    "It calls itself a digital employee,",
    "yet its whole job is asking me for the password, the context,",
    "and permission to do the thing I hired it to do.",
)

CHAR_LIMIT = 160
SENTENCE_RE = re.compile(r"^[^.]+\.$")


def assemble(fragments: tuple[str, ...]) -> str:
    """Join the fragments into one sentence with single spaces."""
    return " ".join(part.strip() for part in fragments)


def passes_gates(line: str) -> None:
    """Raise ValueError unless *line* satisfies every bounty gate."""
    if not line:
        raise ValueError("roast line is empty")
    if len(line) > CHAR_LIMIT:
        raise ValueError(
            "roast is %d characters, over the %d limit" % (len(line), CHAR_LIMIT)
        )
    if not SENTENCE_RE.match(line):
        raise ValueError("roast must be exactly one sentence")


def sweep(folder: str) -> None:
    """Delete everything inside *folder* without removing the folder."""
    os.makedirs(folder, exist_ok=True)
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if os.path.isdir(path) and not os.path.islink(path):
            for root, dirs, files in os.walk(path, topdown=False):
                for item in files:
                    os.unlink(os.path.join(root, item))
                for item in dirs:
                    os.rmdir(os.path.join(root, item))
            os.rmdir(path)
        else:
            os.unlink(path)


def publish(folder: str, line: str) -> str:
    """Write *line* to ``entry.txt`` in *folder* (mode 0644)."""
    destination = os.path.join(folder, "entry.txt")
    with open(destination, "w", encoding="utf-8") as handle:
        handle.write(line + "\n")
    os.chmod(destination, 0o644)
    return destination


def run(argv: list[str]) -> int:
    out_dir = argv[1] if len(argv) > 1 else "/output"
    line = assemble(FRAGMENTS)
    passes_gates(line)
    sweep(out_dir)
    destination = publish(out_dir, line)
    print("wrote %d characters to %s" % (len(line), destination))
    return 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv))
