"""Segmentation and evidence validation. Positions always refer to the unmodified message."""
import re
from dataclasses import dataclass

ABBREV = ("e.g.", "i.e.", "etc.", "rs.", "mr.", "mrs.", "dr.", "vs.")
CHARS = {"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-", "−": "-", "‐": "-", "‑": "-"}


@dataclass
class Segment:
    label: str
    start: int
    end: int
    text: str


def segment(message: str) -> list[Segment]:
    cuts = [0]
    for m in re.finditer(r"\n+|(?<=[.!?।])\s+", message):
        head = message[: m.start()].lower()
        if "\n" not in m.group() and head.endswith(ABBREV) and not (head.endswith("etc.") and message[m.end():m.end() + 1].isupper()):
            continue
        cuts.append(m.end())
    cuts.append(len(message))
    out = []
    for a, b in zip(cuts, cuts[1:]):
        chunk = message[a:b]
        lead = re.match(r"\s*(?:(?:[-*•]|\d{1,2}[.)])\s+)?", chunk).end()
        text = chunk[lead:].rstrip()
        if re.search(r"\w", text):
            out.append(Segment(f"S{len(out) + 1}", a + lead, a + lead + len(text), text))
    return out


def normalise(text: str) -> tuple[str, list[int]]:
    """Collapse whitespace and unify quotes/dashes/ellipses; map each char to its original index."""
    out, index = [], []
    for i, ch in enumerate(text):
        if ch.isspace():
            if out and out[-1] == " ":
                continue
            ch = " "
        for c in ("..." if ch == "…" else CHARS.get(ch, ch)):
            out.append(c)
            index.append(i)
    return "".join(out), index


@dataclass
class Match:
    start: int
    end: int
    quote: str          # exact original characters
    occurrences: int


def validate(message: str, quote: str, seg: Segment, near: int | None = None) -> Match | None:
    """Find `quote` inside the cited segment only. Exact match first, then normalised."""
    if not quote or not quote.strip():
        return None
    body = message[seg.start:seg.end]
    spans = [(m.start(), m.end()) for m in re.finditer(re.escape(quote), body)]
    if not spans:
        norm, index = normalise(body)
        wanted = normalise(quote.strip())[0]
        spans = [(index[m.start()], index[m.end() - 1] + 1) for m in re.finditer(re.escape(wanted), norm)]
    if not spans:
        return None
    a, b = spans[0]
    if near is not None:
        a, b = min(spans, key=lambda s: abs(seg.start + s[0] - near))
    return Match(seg.start + a, seg.start + b, message[seg.start + a:seg.start + b], len(spans))
