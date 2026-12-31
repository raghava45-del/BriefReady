import os
import re
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models as m
from .database import Base, engine, get_db
from .engine.analyzer import ENGINE, analyze
from .engine.brief import compose
from .engine.evidence import segment
from .pdf import to_html, to_pdf
from .schemas import MAX_SEGMENTS, AnalyzeIn, AssumptionIn, BriefContent, RiskPatch

Base.metadata.create_all(engine)
app = FastAPI(title="BriefReady API", version="1.0")

origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=origins != ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

RATE_LIMIT, WINDOW = 20, 60
hits: dict[str, deque] = defaultdict(deque)


@app.exception_handler(RequestValidationError)
async def invalid(_: Request, exc: RequestValidationError):
    # plain message; never echo the submitted text back
    first = exc.errors()[0]
    field = first["loc"][-1]
    return JSONResponse({"detail": f"{field}: {first['msg'].removeprefix('Value error, ')}"}, status_code=422)


def rate_limit(request: Request):
    q = hits[request.client.host if request.client else "?"]
    t = time.monotonic()
    while q and t - q[0] > WINDOW:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        raise HTTPException(429, "Too many analyses. Please wait a minute and try again.")
    q.append(t)


def get_project(project_id: str, db: Session = Depends(get_db)) -> m.Project:
    project = db.get(m.Project, project_id)
    if not project:
        raise HTTPException(404, "Project not found.")
    return project


def row(obj) -> dict:
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}


def iso_utc(dt: datetime) -> str:
    if dt.tzinfo is None:
        return dt.isoformat() + "Z"
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def serialize(p: m.Project) -> dict:
    return {
        "id": p.id, "title": p.title, "engine": p.engine, "created_at": iso_utc(p.created_at),
        "source": p.message.source, "message": p.message.raw_text,
        "segments": [row(s) for s in p.message.segments],
        "requirements": [row(r) for r in p.requirements],
        "risks": [{**row(r), "question": row(r.question)} for r in p.risks],
    }


@app.get("/health")
def health():
    return {"status": "ok", "engine": ENGINE}


@app.post("/api/analyze", status_code=201, dependencies=[Depends(rate_limit)])
def create_analysis(body: AnalyzeIn, db: Session = Depends(get_db)):
    if not body.consent:
        raise HTTPException(400, "Consent is required before a message can be processed.")
    if len(segment(body.message)) > MAX_SEGMENTS:
        raise HTTPException(422, f"Message has more than {MAX_SEGMENTS} segments. Split it up.")
    result = analyze(body.message)
    project = m.Project(title=body.title, engine=ENGINE)
    project.message = m.Message(source=body.source, raw_text=body.message,
                                segments=[m.Segment(label=s.label, start=s.start, end=s.end) for s in result["segments"]])
    columns = {c.name for c in m.Requirement.__table__.columns} - {"id", "project_id"}
    project.requirements = [m.Requirement(**{k: v for k, v in i.items() if k in columns}) for i in result["items"]]
    project.risks = [m.Risk(category=g["category"], severity=g["severity"], title=g["title"], why=g["why"],
                            evidence=g["evidence"], question=m.Question(text=g["question"], priority=g["priority"]))
                     for g in result["gaps"]]
    project.brief = m.Brief(content=compose(body.title, body.source, result))
    db.add(project)
    db.commit()
    db.refresh(project)
    return serialize(project)


@app.get("/api/projects")
def list_projects(db: Session = Depends(get_db)):
    projects = db.scalars(select(m.Project).order_by(m.Project.created_at.desc())).all()
    items = [{
        "id": p.id, "title": p.title, "source": p.message.source, "created_at": iso_utc(p.created_at),
        "confirmed": sum(r.kind == "CONFIRMED" for r in p.requirements),
        "open_risks": sum(not r.resolved for r in p.risks),
        "high_risks": sum(not r.resolved and r.severity == "High" for r in p.risks),
    } for p in projects]
    return {"projects": items, "stats": {"analyses": len(items), "confirmed": sum(i["confirmed"] for i in items),
                                         "open_risks": sum(i["open_risks"] for i in items)}}


@app.get("/api/projects/{project_id}")
def read_project(p: m.Project = Depends(get_project)):
    return serialize(p)


@app.delete("/api/projects/{project_id}", status_code=204)
def delete_project(p: m.Project = Depends(get_project), db: Session = Depends(get_db)):
    db.delete(db.merge(p))
    db.commit()


@app.patch("/api/projects/{project_id}/risks/{risk_id}")
def patch_risk(risk_id: int, body: RiskPatch, p: m.Project = Depends(get_project), db: Session = Depends(get_db)):
    risk = db.get(m.Risk, risk_id)
    if not risk or risk.project_id != p.id:
        raise HTTPException(404, "Risk not found.")
    risk.resolved = body.resolved
    db.commit()
    return {"id": risk.id, "resolved": risk.resolved}


def _sync_assumptions(project: m.Project):
    project.brief.content = {**project.brief.content,
                             "assumptions": [r.text for r in project.requirements if r.kind == "ASSUMPTION"]}


@app.post("/api/projects/{project_id}/assumptions", status_code=201)
def add_assumption(body: AssumptionIn, p: m.Project = Depends(get_project), db: Session = Depends(get_db)):
    p = db.merge(p)
    n = max((int(r.code[1:]) for r in p.requirements if r.kind == "ASSUMPTION"), default=0) + 1
    p.requirements.append(m.Requirement(code=f"A{n}", kind="ASSUMPTION", text=body.text, verified=False,
                                        note="Logged by you. Not approved by the client."))
    p.brief.content = {**p.brief.content, "assumptions": [*p.brief.content["assumptions"], body.text]}
    db.commit()
    return serialize(p)


@app.delete("/api/projects/{project_id}/assumptions/{item_id}")
def remove_assumption(item_id: int, p: m.Project = Depends(get_project), db: Session = Depends(get_db)):
    p = db.merge(p)
    item = next((r for r in p.requirements if r.id == item_id and r.kind == "ASSUMPTION"), None)
    if not item:
        raise HTTPException(404, "Assumption not found.")
    p.requirements.remove(item)
    lines = list(p.brief.content["assumptions"])
    if item.text in lines:
        lines.remove(item.text)
    p.brief.content = {**p.brief.content, "assumptions": lines}
    db.commit()
    return serialize(p)


def brief_out(p: m.Project) -> dict:
    return {**p.brief.content, "updated_at": iso_utc(p.brief.updated_at)}


@app.get("/api/projects/{project_id}/brief")
def read_brief(p: m.Project = Depends(get_project)):
    return brief_out(p)


@app.put("/api/projects/{project_id}/brief")
def save_brief(body: BriefContent, p: m.Project = Depends(get_project), db: Session = Depends(get_db)):
    p = db.merge(p)
    proven = {(r.text, r.quote) for r in p.requirements if r.kind == "CONFIRMED" and r.verified}
    content = body.model_dump()
    for line in content["confirmed"]:
        line["verified"] = (line["text"], line["evidence"]) in proven
        if not line["verified"]:
            line["evidence"] = None
    p.brief.content = content
    db.commit()
    db.refresh(p.brief)
    return brief_out(p)


@app.get("/api/projects/{project_id}/export")
def export(format: str = "pdf", p: m.Project = Depends(get_project)):
    if format == "html":
        return HTMLResponse(to_html(p.title, p.brief.content))
    name = re.sub(r"[^A-Za-z0-9 _-]+", "", p.title).strip() or "project"
    return Response(to_pdf(p.title, p.brief.content), media_type="application/pdf",
                    headers={"Content-Disposition": f"attachment; filename=\"{name} brief.pdf\""})


# Serve the built React app (frontend/dist) from the same origin.
DIST = (Path(__file__).resolve().parents[2] / "frontend" / "dist").resolve()


@app.get("/{path:path}", include_in_schema=False)
def spa(path: str):
    if path.startswith("api/") or not (DIST / "index.html").exists():
        raise HTTPException(404, "Not found.")
    target = (DIST / path).resolve()
    return FileResponse(target if target.is_file() and target.is_relative_to(DIST) else DIST / "index.html")
