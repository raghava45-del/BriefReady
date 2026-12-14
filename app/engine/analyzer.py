"""Local, deterministic, rules-based analysis. No AI model or network access is used.

Pipeline: segment -> extract candidates -> validate evidence -> check expected fields -> score risks.
A future AI extractor only has to return the same candidate dicts; validation stays unchanged.
"""
import logging
import re

from . import rules
from .evidence import normalise, segment, validate

log = logging.getLogger("briefready")
ENGINE = "local-rules"
I = re.IGNORECASE


def _clause(text: str, pos: int) -> tuple[str, str]:
    """(text before the match within its clause, whole clause)."""
    bounds = [0] + [m.end() for m in re.finditer(r"[;:.!?]|,|\bbut\b|\bhowever\b", text, I)] + [len(text)]
    for a, b in zip(bounds, bounds[1:]):
        if a <= pos < b:
            return text[a:pos], text[a:b]
    return text[:pos], text


def _classify(seg_text: str, pos: int, end: int) -> tuple[str, str]:
    before, clause = _clause(seg_text, pos)
    negation = list(re.finditer(rules.NEGATION, before, I))
    if re.search(rules.NOT_EXISTING, before, I):
        return "UNCLEAR", "Mentioned as something that does not exist yet; confirm it is being requested."
    if (negation and len(before[negation[-1].end():].split()) <= 4) or re.match(r"\s*(?:is |are )?not (?:needed|required)", seg_text[end:], I):
        return "EXCLUDED", "The client's wording rules this out."
    if re.search(rules.HEDGE, clause, I):
        return "UNCLEAR", "Tentative wording; not clearly requested."
    if re.search(rules.EXISTING, before, I):
        return "UNCLEAR", "Refers to something that already exists; confirm what work is wanted."
    if seg_text.rstrip().endswith("?") and not re.search(r"\b(?:can|could|would) you\b", seg_text, I):
        return "UNCLEAR", "Raised as a question rather than a request."
    if re.search(rules.REQUEST, seg_text, I) or len(seg_text.split()) <= 5:
        return "CONFIRMED", "Requested in the client's own words."
    return "UNCLEAR", "Mentioned, but not clearly requested."


def extract(message: str, segments) -> list[dict]:
    """Return candidate items: {kind, name, text, segment, quote, near, note}."""
    out = []
    for seg in segments:
        taken: list[tuple[int, int]] = []

        def free(a, b):
            return not any(a < y and x < b for x, y in taken)

        for name, pattern, kind in rules.REQUIREMENTS:
            for m in re.finditer(rf"(?<!\w)(?:{pattern})(?!\w)", seg.text, I):
                if not free(*m.span()):
                    continue
                taken.append(m.span())
                cls, note = _classify(seg.text, *m.span())
                out.append(dict(kind=cls, name=name, type=kind, text=name, segment=seg,
                                quote=m.group().strip(), near=seg.start + m.start(), note=note))

        for pattern, info in rules.VAGUE:
            for m in re.finditer(rf"(?<!\w)(?:{pattern})(?!\w)", seg.text, I):
                before, _ = _clause(seg.text, m.start())
                if not free(*m.span()) or re.search(r"\b(?:not|no need)\s*$", before, I):
                    continue
                taken.append(m.span())
                out.append(dict(kind="UNCLEAR", name="vague", type="vague", area=info[0], info=info,
                                text=f"“{m.group()}” is not defined ({info[0]})", segment=seg,
                                quote=m.group(), near=seg.start + m.start(),
                                note="Stated, but open to several readings."))

        # Stated values for expected fields (budget, deadline, pages...) are confirmed constraints.
        for field in rules.FIELDS:
            if field["key"] not in ("pages", "deadline", "budget"):
                continue
            m = re.search(field["present"], seg.text, I)
            if m:
                cls, note = _classify(seg.text, *m.span())
                if re.search(r"\b(?:no|not) (?:fixed )?(?:deadline|budget)", seg.text, I):
                    continue
                label = {"pages": "Size", "deadline": "Timeline", "budget": "Budget"}[field["key"]]
                if cls == "UNCLEAR" and re.search(rules.REQUEST, seg.text, I) is None and not re.search(rules.HEDGE, seg.text, I):
                    cls, note = "CONFIRMED", "Stated in the client's own words."
                out.append(dict(kind=cls, name=field["key"], type="constraint", text=f"{label}: {m.group().strip()}",
                                segment=seg, quote=m.group().strip(), near=seg.start + m.start(), note=note))

        # Requirements outside the lexicon: keep the client's own wording.
        if not any(c["segment"] is seg and c["type"] in ("project", "feature") for c in out):
            m = re.search(rules.GENERIC, seg.text, I)
            if m:
                cls, note = _classify(seg.text, m.start(), m.end())
                lead = _clause(seg.text, m.start())[0]  # keep the subject: "Users should ..."
                begin = m.start() - len(lead) + len(lead) - len(lead.lstrip())
                quote = re.sub(r"^(?:and|also|plus)\s+", "", seg.text[begin:m.end()], flags=I).rstrip(" .!?")
                out.append(dict(kind=cls, name="generic:" + quote.lower(), type="feature",
                                text=quote[0].upper() + quote[1:], segment=seg, quote=quote,
                                near=seg.start + begin, note=note))
    return out


def verify_candidates(message: str, candidates: list[dict]) -> list[dict]:
    """Guardrail: nothing stays CONFIRMED unless its quote is found in the cited segment."""
    items = []
    for c in candidates:
        seg = c["segment"]
        match = validate(message, c["quote"], seg, c.get("near"))
        item = {**c, "segment_label": seg.label, "verified": bool(match), "start": None, "end": None, "occurrences": 0}
        if match:
            item.update(quote=match.quote, start=match.start, end=match.end, occurrences=match.occurrences)
        elif item["kind"] in ("CONFIRMED", "EXCLUDED"):
            item.update(kind="UNCLEAR", note="Evidence could not be verified, so this is not confirmed.")
            log.warning("Unverified evidence downgraded in segment %s", seg.label)
        items.append(item)
    return items


def _merge(items: list[dict]) -> list[dict]:
    """One row per requirement; disagreement between mentions becomes UNCLEAR with both quotes."""
    out, seen = [], {}
    for item in items:
        key = item["name"] if item["type"] != "vague" else "vague:" + normalise(item["quote"].lower())[0]
        first = seen.get(key)
        if not first:
            seen[key] = item
            out.append(item)
            continue
        kinds = {first["kind"], item["kind"]}
        if kinds == {"CONFIRMED", "EXCLUDED"}:
            first.update(kind="UNCLEAR", text=f"{first['text']}: contradictory statements",
                         note="The client both asks for this and rules it out.",
                         quote2=item["quote"], start2=item["start"], end2=item["end"], contradiction=True)
        elif item["kind"] == "CONFIRMED" and first["kind"] == "UNCLEAR" and not first.get("contradiction"):
            first.update(item)
    # "app" is redundant when a more specific app type was found
    if any(i["name"] in ("Mobile app", "Web app") for i in out):
        out = [i for i in out if i["name"] != "App"]
    return out


def _severity(score: int) -> str:
    return "High" if score >= 7 else "Medium" if score >= 4 else "Low"


def analyze(message: str) -> dict:
    segments = segment(message)
    items = _merge(verify_candidates(message, extract(message, segments)))
    gaps: list[dict] = []  # each gap produces one risk and one question

    # Timeline contradiction: urgent and relaxed wording in the same message.
    def find(pattern):
        for seg in segments:
            m = re.search(pattern, seg.text, I)
            if m and not (pattern == rules.URGENT and re.search(r"\bnot\s+$", seg.text[:m.start()], I)):
                return validate(message, m.group(), seg), seg
        return None

    urgent, relaxed = find(rules.URGENT), find(rules.RELAXED)
    if urgent and relaxed:
        a, b = urgent[0], relaxed[0]
        items = [i for i in items if not (i["name"] == "deadline" or (i.get("area") == "timeline"))]
        items.append(dict(kind="UNCLEAR", type="constraint", name="timeline-conflict", text="Timeline: contradictory statements",
                          segment_label=urgent[1].label, quote=a.quote, start=a.start, end=a.end, verified=True,
                          occurrences=a.occurrences, quote2=b.quote, start2=b.start, end2=b.end,
                          note="Two statements disagree. BriefReady does not pick one."))
        gaps.append(dict(category="Timeline", score=9, priority="P1", title="Contradictory timeline",
                         why="Planning on either statement could disappoint the client.", evidence=f"“{a.quote}” / “{b.quote}”",
                         question=f"You said “{a.quote}” and also “{b.quote}”. Which is right, and is there a fixed date?",
                         topic="deadline"))

    for item in items:
        if item["type"] == "vague":
            _, question, category, title, why, score = item["info"]
            gaps.append(dict(category=category, score=score, title=title.format(q=item["quote"]),
                             why=why.format(q=item["quote"]), evidence=item["quote"], topic=item["area"],
                             priority="P1" if item["area"] == "timeline" or score >= 7 else "P2",
                             question=question.format(q=item["quote"])))
        elif item["kind"] == "UNCLEAR" and item["name"] != "timeline-conflict":
            gaps.append(dict(category="Scope", score=5, priority="P2", title=f"Unconfirmed item: {item['text']}",
                             why="If it is built without agreement it is unpaid work; if skipped, the client may expect it.",
                             evidence=item["quote"], topic=item["name"],
                             question=f"You mentioned “{item['quote']}”. Should this be part of the project?"))

    requested = {i["name"] for i in items if i["kind"] in ("CONFIRMED", "UNCLEAR")}
    projects = {i["name"] for i in items if i["type"] == "project" and i["kind"] != "EXCLUDED"}
    web = projects & {"Website", "Web app", "Landing page", "E-commerce store"}
    for f in rules.FIELDS:
        when = f["when"]
        applies = (when is None or (when == "project" and (projects or requested)) or (when == "web" and web)
                   or when in requested)
        if not applies or re.search(f["present"], message, I) or (f["key"] == "deadline" and urgent and relaxed):
            continue
        if f["key"] == "pages" and "Landing page" in projects:
            continue
        items.append(dict(kind="MISSING", type="field", name=f["key"], text=f["label"], segment_label=None,
                          quote=None, start=None, end=None, verified=False, occurrences=0,
                          note=f["why"], suggestion=f["assume"]))
        # "quickly" already raises the deadline as a timeline risk; merge instead of duplicating
        timeline = next((g for g in gaps if g["category"] == "Timeline"), None) if f["key"] == "deadline" else None
        if timeline:
            timeline.update(question=f["question"], topic="deadline", priority="P1", score=max(timeline["score"], 8))
            continue
        # likewise a vague style word and missing references are one decision
        style = next((g for g in gaps if g["category"] == "Design ambiguity"), None) if f["key"] == "design" else None
        if style:
            style.update(question=f"When you say “{style['evidence']}”, could you share two or three example sites "
                                  "you like, plus any brand colours or logo?", topic="design")
            continue
        gaps.append(dict(category=f["category"], score=f["severity"], priority=f["priority"], title=f"Missing: {f['label']}",
                         why=f["why"], evidence=None, question=f["question"], topic=f["key"]))

    order = {"P1": 0, "P2": 1, "P3": 2}
    gaps.sort(key=lambda g: (order[g["priority"]], -g["score"]))
    for n, g in enumerate(gaps, 1):
        g.update(severity=_severity(g["score"]), ref=n)

    counts: dict[str, int] = {}
    for item in items:
        prefix = {"CONFIRMED": "R", "UNCLEAR": "U", "MISSING": "M", "EXCLUDED": "X"}[item["kind"]]
        counts[prefix] = counts.get(prefix, 0) + 1
        item["code"] = f"{prefix}{counts[prefix]}"

    return {"segments": segments, "items": items, "gaps": gaps}
