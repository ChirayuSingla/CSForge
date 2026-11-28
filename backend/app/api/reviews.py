import json
import subprocess
import sys
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..database.session import get_db
from ..models.entities import Preference, Project, Review
from ..modules.ai.provider import ask, status
from ..modules.code_analysis.reviewer import review
from ..schemas.projects import FileInput, ProjectUpdate
from ..services.common import require, uid

router = APIRouter(prefix="/api")
DB = Annotated[Session, Depends(get_db)]


class AIFinding(BaseModel):
    file: str
    line: int = Field(ge=1)
    end_line: int = Field(ge=1)
    category: Literal["bug", "performance", "improvement", "maintainability", "security"]
    severity: Literal["error", "warning", "info"]
    certainty: Literal["definite", "potential", "style"]
    title: str
    explanation: str
    why: str
    recommendation: str
    impact: str
    concept: str
    suggested_code: str | None = Field(default=None, max_length=300000)


class AIReview(BaseModel):
    summary: str
    findings: list[AIFinding] = Field(max_length=30)
    complexity_time: str
    complexity_space: str
    complexity_explanation: str


class ReviewInput(BaseModel):
    files: list[FileInput] = Field(min_length=1, max_length=30)
    use_ai: bool = False


@router.post("/projects/{identity}/format")
def format_python(identity: str, body: ReviewInput, db: DB):
    project = require(db, Project, identity)
    if project.language != "python":
        raise HTTPException(422, "Formatting is currently available for Python projects")
    ProjectUpdate(name=project.name, files=body.files)
    files = []
    for file in body.files:
        content = file.content
        if file.path.endswith(".py"):
            try:
                result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "ruff",
                        "format",
                        "--isolated",
                        "--no-cache",
                        "--stdin-filename",
                        "main.py",
                        "-",
                    ],
                    input=content,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=8,
                )
            except (OSError, subprocess.TimeoutExpired):
                raise HTTPException(503, "Python formatter is unavailable")
            if result.returncode:
                raise HTTPException(422, "Formatting failed. Fix Python syntax before formatting.")
            content = result.stdout
        files.append({"path": file.path, "content": content})
    return {"files": files}


@router.get("/ai/status")
def ai_status():
    return status()


@router.post("/projects/{identity}/review")
def review_project(identity: str, body: ReviewInput, db: DB):
    project = require(db, Project, identity)
    ProjectUpdate(name=project.name, files=body.files)
    files = [f.model_dump() for f in body.files]
    result = review(files, project.language)
    if body.use_ai:
        model = ask(
            "You are a careful code reviewer. Review working and broken code. Report only supported findings with precise locations. Distinguish definite bugs, potential issues, and style. suggested_code is the complete proposed replacement file or null. Explain complexity assumptions. Suggestions have not been tested.",
            json.dumps({"language": project.language, "files": files}),
            AIReview,
        )
        by_name = {f.path: f.content for f in body.files}
        validated = []
        for f in model.findings:
            if f.file not in by_name or f.end_line < f.line or f.end_line > len(by_name[f.file].splitlines()) + 1:
                continue
            validated.append({**f.model_dump(), "id": uid(), "source": "AI · unverified", "edits": []})
        result["findings"] += validated
        result["summary"] += " " + model.summary
        result["complexity"] = {
            "time": model.complexity_time,
            "space": model.complexity_space,
            "explanation": model.complexity_explanation,
            "confidence": "AI estimate · inspect assumptions",
        }
    result["original_files"] = files
    db.add(Review(id=uid(), project_id=identity, data=result))
    db.commit()
    return result


class AssistInput(BaseModel):
    mode: Literal["teacher", "reviewer", "interviewer", "socratic", "translate"]
    question: str = Field(min_length=1, max_length=8000)
    files: list[FileInput] = Field(min_length=1, max_length=30)
    target_language: Literal["c", "cpp", "csharp", "python", "java"] = "python"


@router.post("/projects/{identity}/assist")
def assist(identity: str, body: AssistInput, db: DB):
    project = require(db, Project, identity)
    ProjectUpdate(name=project.name, files=body.files)
    pref = db.get(Preference, "general")
    hint_first = pref.value.get("hint_first", True) if pref else True
    modes = {
        "teacher": "Explain concepts step by step with examples.",
        "reviewer": "Review the reasoning and state uncertainty.",
        "interviewer": "Ask one technical question about this code. Adapt to the student's answer.",
        "socratic": "Give one progressive hint and a guiding question. Never reveal a full solution.",
        "translate": f"Translate to {body.target_language}. Preserve the algorithm and explain syntax and memory-management differences. Mark all translations as untested. Do not imply equivalent runtime performance.",
    }
    response = ask(
        modes[body.mode]
        + (
            " Hint First is enabled: provide conceptual hints instead of a full replacement solution."
            if hint_first and body.mode != "translate"
            else ""
        ),
        json.dumps(
            {"language": project.language, "question": body.question, "files": [f.model_dump() for f in body.files]}
        ),
    )
    return {"response": response, "source": "Configured AI provider · unverified"}
