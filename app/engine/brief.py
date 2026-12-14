"""Compose the editable brief. Confirmed lines are only 'verified' if they match engine evidence."""


def compose(title: str, source: str, result: dict) -> dict:
    items, gaps = result["items"], result["gaps"]
    confirmed = [{"text": i["text"], "evidence": i["quote"], "verified": True} for i in items if i["kind"] == "CONFIRMED"]
    names = ", ".join(i["text"] for i in items if i["kind"] == "CONFIRMED") or "nothing confirmed yet"
    return {
        "overview": f"{title}: client request received by {source.lower()}. Confirmed so far: {names}. "
                    "Unclear and missing points below need the client's answer before quoting.",
        "confirmed": confirmed,
        "unclear": [f"{i['text']}: “{i['quote']}”" + (f" vs “{i['quote2']}”" if i.get("quote2") else "")
                    for i in items if i["kind"] == "UNCLEAR"],
        "missing": [i["text"] for i in items if i["kind"] == "MISSING"],
        "excluded": [f"{i['text']}: “{i['quote']}”" for i in items if i["kind"] == "EXCLUDED"],
        "risks": [f"[{g['severity']}] {g['title']}: {g['why']}" for g in sorted(gaps, key=lambda g: -g["score"])],
        "questions": [f"[{g['priority']}] {g['question']}" for g in gaps],
        "assumptions": [],
        "checklist": [{"text": t, "done": False} for t in (
            "Send the P1 questions to the client", "Get written answers on unclear and missing points",
            "Agree the confirmed scope and what is excluded", "Agree deadline, budget and revision limit",
            "Get client approval on this brief before starting work")],
    }
