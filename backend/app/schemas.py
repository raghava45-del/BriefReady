from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, field_validator

MAX_CHARS = 5000
MAX_SEGMENTS = 100
Line = Annotated[str, StringConstraints(max_length=1000)]


class AnalyzeIn(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    message: str = Field(max_length=MAX_CHARS)  # deliberately not stripped: stored unchanged
    source: Literal["Chat", "Email", "Other"] = "Chat"
    consent: bool

    @field_validator("message")
    @classmethod
    def not_blank(cls, v):
        if not v.strip():
            raise ValueError("Paste a client message first.")
        return v


class ConfirmedLine(BaseModel):
    text: Line
    evidence: Line | None = None
    verified: bool = False  # ignored on input; recomputed by the server


class CheckItem(BaseModel):
    text: Line
    done: bool = False


Lines = Annotated[list[Line], Field(max_length=100)]


class BriefContent(BaseModel):
    overview: str = Field(max_length=4000)
    confirmed: list[ConfirmedLine] = Field(max_length=100)
    unclear: Lines
    missing: Lines
    excluded: Lines = []
    risks: Lines
    questions: Lines
    assumptions: Lines
    checklist: list[CheckItem] = Field(max_length=100)


class RiskPatch(BaseModel):
    resolved: bool


class AssumptionIn(BaseModel):
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
