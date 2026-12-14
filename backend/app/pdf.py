"""Brief export: PDF (fpdf2, bundled DejaVu font) and a printable HTML view for any script."""
from html import escape
from pathlib import Path

from fpdf import FPDF

FONTS = Path(__file__).parent / "fonts"


def sections(brief: dict):
    yield "Project overview", [brief["overview"]]
    yield "Confirmed requirements", [
        f"{c['text']} — evidence: “{c['evidence']}”" if c["verified"] else f"{c['text']} — added by editor, NOT evidence-verified"
        for c in brief["confirmed"]]
    for key, title in (("unclear", "Unclear requirements"), ("missing", "Missing information"),
                       ("excluded", "Ruled out by the client"), ("risks", "Risks"), ("questions", "Client questions"),
                       ("assumptions", "Assumptions (unapproved — confirm with the client)")):
        if brief.get(key) or key != "excluded":
            yield title, brief.get(key, [])
    yield "Checklist", [f"[{'x' if c['done'] else ' '}] {c['text']}" for c in brief["checklist"]]


def to_pdf(title: str, brief: dict) -> bytes:
    pdf = FPDF()
    pdf.add_font("dv", "", FONTS / "DejaVuSans.ttf")
    pdf.add_font("dv", "B", FONTS / "DejaVuSans-Bold.ttf")
    pdf.set_auto_page_break(True, 18)
    pdf.add_page()

    def write(text, size=10, bold=False, color=(30, 41, 59), gap=1):
        pdf.set_font("dv", "B" if bold else "", size)
        pdf.set_text_color(*color)
        pdf.multi_cell(0, size * 0.55, text, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(gap)

    write("BriefReady — Project brief", 9, color=(13, 148, 136))
    write(title, 18, True, (11, 23, 54), 3)
    for heading, lines in sections(brief):
        pdf.ln(3)
        write(heading, 12, True, (13, 118, 110), 2)
        for line in lines or ["None recorded."]:
            write(line if heading in ("Project overview", "Checklist") else f"•  {line}")
    return bytes(pdf.output())


def to_html(title: str, brief: dict) -> str:
    body = "".join(
        f"<h2>{escape(h)}</h2><ul>{''.join(f'<li>{escape(x)}</li>' for x in lines or ['None recorded.'])}</ul>"
        for h, lines in sections(brief))
    return (f"<!doctype html><meta charset='utf-8'><title>{escape(title)} — brief</title>"
            "<style>body{font:14px/1.5 system-ui,sans-serif;max-width:720px;margin:32px auto;padding:0 16px;color:#1e293b}"
            "h1{color:#0b1736}h2{color:#0f766e;font-size:15px;margin-top:24px;break-after:avoid}li{white-space:pre-wrap}"
            "@media print{button{display:none}}</style>"
            f"<button onclick='print()'>Print / Save as PDF</button><h1>{escape(title)}</h1>{body}")
