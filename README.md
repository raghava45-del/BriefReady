# BriefReady

Turns vague client messages into evidence-backed project briefs. Team Code Syndicates.

## Run (Python 3.10+)

The frontend is already built, so only Python is needed.

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app
```

Open http://127.0.0.1:8000 (API docs at /docs).

## Develop (Node 20.19+ or 22.12+)

Run the backend with `uvicorn app.main:app --reload`, then:

```bash
cd frontend
npm install
npm run dev      # http://localhost:5173
npm run build    # refresh frontend/dist after changes
```

## Test

```bash
cd backend
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest
```

## How the analysis works

Local rules only (no AI, no network): segment → extract → validate evidence → check expected fields → score risks.

- Rules and wording: `backend/app/engine/rules.py`
- A quote is matched inside its segment (exact, then whitespace/quote/dash-insensitive). No match, no "Confirmed".
- To add Gemini later: write an extractor returning the same candidate dicts as `extract()`. Keep
  `verify_candidates()` after it, keep the key on the server, and update the consent text.

## Extra endpoints

`PATCH /api/projects/{id}/risks/{risk_id}`, `POST|DELETE /api/projects/{id}/assumptions`,
`GET /api/projects/{id}/export?format=html` (print view).

## Limitations

- English wording rules; unusual phrasing can be missed or misread. Review every result.
- A verified quote proves the words exist, not that the interpretation is right.
- The PDF font does not cover Devanagari and some other scripts; use Print view for those.
- No accounts: anyone who can reach the server can read and delete projects. Run it locally or as a demo only.
- Rate limit (20 analyses a minute) is per process and in memory.

Fonts: DejaVu Sans (free licence), bundled for PDF export.
