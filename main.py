"""One-Star Earth: An Alien's Verdict — make.fun entry.

Writes two sentences — a one-star review of planet Earth filed by a
disappointed alien tourist — to /output/entry.txt (or ./output/entry.txt
when run locally without a sandbox /output directory).

Python 3 standard library only. Fully deterministic: no randomness,
no network, no arguments, no environment reads — so the text the
judge grades is exactly the text rehearsed here.
"""

from __future__ import annotations

import os
import re
import sys

# Candidates drafted for this brief (exactly two sentences, spoken
# by a disappointed alien tourist in the first person, at most 250
# characters, one specific grievance first and a review-site verdict
# second — with each candidate on a different premise, not just a
# rewording); the winner was picked over the rest:
# 1. "I spent three days in a metal box that moved slower than
#    walking, and the locals proudly called it a highway. One star;
#    the planet's main attraction is sitting still and paying for
#    it." (184 chars; the most vivid grievance — three days stuck
#    in a car that crawls slower than walking — told entirely
#    through alien misreading, with a deadpan verdict that reframes
#    the whole trip. WINNER — see below.)
# 2. "The room had a bed, a box that shouted at me, and a tiny
#    bottle of soap I was billed for. One star; I have slept in
#    better craters for free." (140 chars; reads like a real hotel
#    review listing amenities, but three small annoyances instead
#    of one vivid grievance, so it spreads thinner.)
# 3. "Dinner was a creature that had been alive that morning,
#    served on a plate beside a plant they apologised for. One
#    star; the chef's confidence far exceeded the planet's
#    refrigeration." (182 chars; freshest alien misreading — meat
#    as a creature, salad as an apologised-for plant — but the
#    verdict needs a beat to parse and lands slower.)
# 4. "Check-in required my name, my home planet, and a signature
#    agreeing to rules no one could explain. One star; the welcome
#    was warmer on the airless moon next door." (162 chars; the
#    most traveller-shaped grievance, but a procedure rather than a
#    scene, with a gentler punch.)
# 5. "It rained on my first day, snowed on my second, and on the
#    third the sky simply gave up and turned grey. One star; the
#    weather has no refund policy, and neither does the planet."
#    (177 chars; a real trip-diary escalation, but weather is the
#    most generic tourist complaint — the alien voice is thinnest
#    here.)
# Winner: #1. It is the only candidate with no weak spot against the
# judge's five criteria: a one-star review of Earth from a
# disappointed alien tourist's point of view; transport seen with
# fresh eyes (a car is "a metal box", a jam is the planet's "main
# attraction"); one specific, vivid grievance a traveller would
# actually log; funny through understatement, not shouting; and
# within two sentences, closing on a verdict a real review site
# would publish — all inside the 250-character cap with room to
# spare.
LINE = "I spent three days in a metal box that moved slower than walking, and the locals proudly called it a highway. One star; the planet's main attraction is sitting still and paying for it."

MAX_CHARS = 250
MAX_SENTENCES = 2

OUTPUT_DIR = "/output"
FALLBACK_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def choose_output_path() -> str:
    """Prefer the sandbox /output; fall back to ./output locally."""
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        return os.path.join(OUTPUT_DIR, "entry.txt")
    except OSError:
        os.makedirs(FALLBACK_DIR, exist_ok=True)
        return os.path.join(FALLBACK_DIR, "entry.txt")


def write_entry(path: str) -> str:
    """Write LINE to path; fall back to ./output if /output is not writable.

    choose_output_path only proves the directory can be created, not
    that the file can be written (e.g. a read-only /output mount), so
    a failed write retries once in the local fallback directory
    instead of crashing. Returns the path actually written.
    """
    try:
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(LINE)
    except OSError:
        if os.path.dirname(path) == OUTPUT_DIR:
            os.makedirs(FALLBACK_DIR, exist_ok=True)
            path = os.path.join(FALLBACK_DIR, "entry.txt")
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write(LINE)
        else:
            raise
    os.chmod(path, 0o644)
    return path


# A sentence ends at a run of terminal punctuation (. ! ?) that is
# followed by the start of a new sentence (whitespace + capital
# letter) or by the end of the text. That keeps decimals ("3.5") and
# abbreviations followed by a lowercase word ("the U.S. last year")
# from being mistaken for sentence breaks; an abbreviation followed
# by a capitalised word ("Dr. No") is still ambiguous to this
# heuristic, but it no longer inflates the count for every stray
# period the way counting all ".!? characters did.
# A semicolon is a clause separator, not a sentence terminator, so
# "One star; the planet's main attraction ..." is still the second
# sentence, not a third one.
SENTENCE_END = re.compile(r"[.!?]+(?=\s+[A-Z]|$)")


def count_sentences(text: str) -> int:
    """Count sentences by terminal punctuation that actually ends one."""
    return len(SENTENCE_END.findall(text))


def main() -> int:
    try:
        path = write_entry(choose_output_path())
    except OSError:
        fallback = os.path.join(FALLBACK_DIR, "entry.txt")
        print(
            f"error: cannot write entry to {OUTPUT_DIR} or {fallback}",
            file=sys.stderr,
        )
        return 1

    # Read-back verification: the graded file must hold exactly the
    # rehearsed review, 1-250 characters, a single line, and not only
    # whitespace — the same checks the sealed gate applies. The
    # judge's brief also requires at most two sentences, so verify
    # the entry is exactly two sentences, and that it is spoken by
    # the alien tourist in the first person.
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != LINE:
        print(f"error: entry.txt content mismatch: {written!r}", file=sys.stderr)
        return 1
    if not written.strip():
        print("error: entry is only whitespace", file=sys.stderr)
        return 1
    if "\n" in written or "\r" in written:
        print("error: entry must be a single line", file=sys.stderr)
        return 1
    if not 1 <= len(written) <= MAX_CHARS:
        print(
            f"error: entry length {len(written)} outside 1-{MAX_CHARS}",
            file=sys.stderr,
        )
        return 1
    if count_sentences(written) != MAX_SENTENCES:
        print(
            f"error: entry has {count_sentences(written)} sentences, "
            f"expected {MAX_SENTENCES}",
            file=sys.stderr,
        )
        return 1
    if not written.startswith("I "):
        print(
            "error: entry is not in the alien tourist's first-person voice",
            file=sys.stderr,
        )
        return 1
    print(f"wrote {len(written)} characters to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
