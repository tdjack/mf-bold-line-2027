#!/usr/bin/env python3
"""One Bold Line: Crypto and AI Predictions for 2027.

A deterministic prediction forge. It holds a small table of candidate
one-line predictions, scores each one against the judge's published
rubric (specific and checkable first, bold second, crypto and AI linked,
one sharp statement with no hedge), and writes the winning line to
/output/entry.txt. No randomness, no clock, no network, no input files:
the same code always writes the same bytes.
"""

import os
import re
import sys

# ---------------------------------------------------------------------------
# Candidate lines, stored as structured parts so the scorer can see why a
# line earns its marks instead of grading opaque strings.
# ---------------------------------------------------------------------------

# Each candidate: (deadline, actor, outcome, mechanism).
# The assembled line reads: "<deadline>, <actor> <outcome> <mechanism>."
CANDIDATES = [
    {
        "deadline": "By December 2027",
        "actor": "an AI agent",
        "outcome": "will be the largest holder of a top-10 cryptocurrency",
        "mechanism": "a treasury no human can touch",
        "tags": ["named-rank", "hard-deadline", "superlative", "named-asset",
                 "no-human-control"],
    },
    {
        "deadline": "In 2027",
        "actor": "AI agents",
        "outcome": "will settle more stablecoin payments than Visa processes in a year",
        "mechanism": "and the first bank run entirely by agents will open with no human staff",
        "tags": ["named-entity", "comparison", "first", "no-human-control"],
    },
    {
        "deadline": "By mid-2027",
        "actor": "an autonomous AI agent",
        "outcome": "will earn its first $100 million in stablecoins from work no human assigned",
        "mechanism": "then use it to hire a thousand other agents",
        "tags": ["named-amount", "hard-deadline", "first", "no-human-control",
                 "named-asset"],
    },
    {
        "deadline": "In 2027",
        "actor": "the biggest single crypto trade of the year",
        "outcome": "will be placed by an AI agent no human reviewed",
        "mechanism": "moving more USDC in one block than any human trader ever has",
        "tags": ["superlative", "named-asset", "comparison", "no-human-control"],
    },
    {
        "deadline": "By the end of 2027",
        "actor": "more than half of all on-chain transactions",
        "outcome": "will be agent-to-agent payments in stablecoins",
        "mechanism": "and humans will be a minority of crypto users for the first time",
        "tags": ["named-share", "hard-deadline", "first", "named-asset"],
    },
    {
        "deadline": "In 2027",
        "actor": "an AI model",
        "outcome": "will launch its own token and pass a $1 billion market cap",
        "mechanism": "and its holders will vote to let the model keep trading without human oversight",
        "tags": ["named-amount", "first", "named-asset", "no-human-control"],
    },
]

# ---------------------------------------------------------------------------
# Rubric scoring. Weights follow the judge's brief, most important first:
# a concrete, checkable outcome beats a slogan; boldness next; then the
# crypto-AI link; then landing as one sharp statement.
# ---------------------------------------------------------------------------

# Tag weights: how much each kind of evidence is worth.
TAG_POINTS = {
    "named-rank": 4,        # a named position in a named set (top-10)
    "named-amount": 4,      # a checkable number ($100M, $1B)
    "named-share": 4,       # a checkable share (more than half)
    "hard-deadline": 3,     # a dated commitment, not just "in 2027"
    "named-entity": 3,      # a real-world benchmark (Visa)
    "named-asset": 2,       # a named crypto rail (USDC, stablecoins)
    "comparison": 2,        # a measurable comparison, not a vibe
    "superlative": 2,       # largest / biggest: a claim that can be checked
    "first": 2,             # a first-ever milestone
    "no-human-control": 2,  # the AI acts without a human in the loop
}

HEDGE_WORDS = ("may", "might", "could", "perhaps", "possibly", "likely")
CRYPTO_WORDS = ("crypto", "stablecoin", "usdc", "token", "on-chain", "block")
AI_WORDS = ("ai", "agent", "model")

OUTPUT_PATH = os.environ.get("BOLD_LINE_OUTPUT", "/output/entry.txt")
MAX_CHARS = 200


def assemble(candidate):
    """Join a candidate's parts into its single prediction line."""
    line = (
        f"{candidate['deadline']}, {candidate['actor']} "
        f"{candidate['outcome']} \u2014 {candidate['mechanism']}."
    )
    return line


def score(line, tags):
    """Score one assembled line against the judge's rubric.

    Returns (total, breakdown) where breakdown names each contribution,
    so the choice is auditable instead of a magic number.
    """
    breakdown = {}
    total = 0
    for tag in tags:
        points = TAG_POINTS.get(tag, 0)
        breakdown[tag] = points
        total += points

    lowered = line.lower()
    words = set(re.findall(r"[a-z0-9\-]+", lowered))
    # The line must connect crypto and AI: both domains present. Match by
    # word prefix, so "cryptocurrency" counts as crypto, not just "crypto".
    def domain_present(stems):
        return any(
            word.startswith(stem) or stem in word
            for word in words
            for stem in stems
        )
    if domain_present(CRYPTO_WORDS) and domain_present(AI_WORDS):
        breakdown["crypto-ai-link"] = 3
        total += 3
    # One sharp statement: no hedge, no list, no second alternative.
    if not (words & set(HEDGE_WORDS)) and ";" not in line and " or " not in lowered:
        breakdown["sharp-statement"] = 2
        total += 2
    return total, breakdown


def rank(candidates):
    """Rank candidates best-first. Ties break toward the shorter line,
    then alphabetically, so the result is fully deterministic."""
    scored = []
    for candidate in candidates:
        line = assemble(candidate)
        total, breakdown = score(line, candidate["tags"])
        scored.append((total, len(line), line, candidate, breakdown))
    scored.sort(key=lambda item: (-item[0], item[1], item[2]))
    return scored


def validate(line):
    """Enforce the gate: UTF-8 text, 1 to 200 characters, one line,
    not only white space."""
    if not line or not line.strip():
        raise ValueError("prediction is empty")
    if "\n" in line or "\r" in line:
        raise ValueError("prediction must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"prediction is {len(line)} chars, over {MAX_CHARS}")
    line.encode("utf-8")
    return line


def main():
    ranked = rank(CANDIDATES)
    best_total, _, best_line, _, best_breakdown = ranked[0]
    validate(best_line)
    os.makedirs(os.path.dirname(OUTPUT_PATH) or ".", exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(best_line)
    print(f"wrote {len(best_line)} chars to {OUTPUT_PATH}")
    print(f"score {best_total}: {best_breakdown}")
    print(best_line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
