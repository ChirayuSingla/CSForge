from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database.session import get_db
from ..models.entities import (
    LearningEvidence,
    LessonUnit,
    PracticeSession,
    Preference,
    Problem,
    ProblemAttempt,
    ProblemTopic,
    Project,
    Revision,
)
from ..modules.code_execution.runner import execute
from ..modules.learning.engine import award, context_key
from ..modules.leetcode.bank import grading_signature, lesson_task_matches
from ..modules.leetcode.judging import execute_problem
from ..schemas.learning import LearningContext
from ..schemas.projects import Language, ProjectCreate
from ..services.common import all_rows, record, require, serialize, uid
from .projects import create_project, project_data

router = APIRouter(prefix="/api")
DB = Annotated[Session, Depends(get_db)]


def public_problem(problem):
    row = serialize(problem)
    row["topics"] = list(dict.fromkeys([problem.topic, *problem.data.get("additional_topics", [])]))
    row["data"] = {
        k: v
        for k, v in problem.data.items()
        if k not in {"tests", "solution", "solution_files", "hints", "lesson_task_hash"}
    }
    return row


@router.get("/problems")
def problems(db: DB):
    attempts = all_rows(db, ProblemAttempt)
    rows = all_rows(db, Problem)
    signatures = {p.id: grading_signature(p.data) for p in rows}
    current_solved = {
        a.problem_id
        for a in attempts
        if a.status == "passed" and a.result.get("question_hash") == signatures.get(a.problem_id)
    }
    return [
        {
            **public_problem(p),
            "attempts": len([a for a in attempts if a.problem_id == p.id]),
            "status": "solved"
            if p.id in current_solved
            else "needs_revision"
            if any(a.status == "passed" for a in attempts if a.problem_id == p.id)
            else "attempted"
            if any(a.problem_id == p.id for a in attempts)
            else "unsolved",
        }
        for p in rows
    ]


@router.get("/problems/{identity}")
def problem(identity: str, db: DB):
    return {
        **public_problem(require(db, Problem, identity)),
        "attempts": [
            serialize(a)
            for a in db.scalars(
                select(ProblemAttempt)
                .where(ProblemAttempt.problem_id == identity)
                .order_by(ProblemAttempt.created_at.desc())
                .limit(20)
            )
        ],
    }


class HintInput(BaseModel):
    level: int = Field(ge=1, le=3)
    session_id: str | None = Field(default=None, max_length=64)


@router.post("/problems/{identity}/hint")
def hint(identity: str, body: HintInput, db: DB):
    p = require(db, Problem, identity)
    key = "hint:" + identity
    existing = db.get(Preference, key)
    level = max(body.level, existing.value.get("level", 0) if existing else 0)
    db.merge(Preference(key=key, value={"level": level}))
    if body.session_id:
        session = require(db, PracticeSession, body.session_id)
        if session.problem_id != identity:
            raise HTTPException(422, "Practice session belongs to another problem.")
        session.hints_used = max(session.hints_used, body.level)
    db.commit()
    return {"hint": p.data["hints"][body.level - 1], "level": body.level}


@router.post("/problems/{identity}/solution")
def solution(identity: str, db: DB):
    p = require(db, Problem, identity)
    return {
        "solution": p.data["solution"],
        "explanation": p.data["hints"][-1],
        "time": p.data["time_complexity"],
        "space": p.data["space_complexity"],
        "source": p.data["source"],
        "derivation": p.data.get("derivation", []),
    }


class WorkspaceInput(LearningContext):
    language: Language


@router.post("/problems/{identity}/workspace")
def workspace(identity: str, body: WorkspaceInput, db: DB):
    p = require(db, Problem, identity)
    if p.data.get("languages") and body.language not in p.data["languages"]:
        raise HTTPException(422, "Choose a language supported by this exercise.")
    name = f"Practice · {p.title}"
    existing = db.scalar(select(Project).where(Project.name == name, Project.language == body.language))
    scope = context_key(db, body)
    if p.data.get("lesson_unit_id"):
        from .learning_engine import WorkspaceInput as LessonWorkspaceInput
        from .learning_engine import exercise_workspace

        unit = db.get(LessonUnit, p.data["lesson_unit_id"])
        task = (
            next((t for t in unit.content.get("code_tasks", []) if t["id"] == p.data["lesson_task_id"]), None)
            if unit
            else None
        )
        if unit and unit.publication_state == "published" and task and lesson_task_matches(p, unit, task):
            data = exercise_workspace(unit.id, task["id"], LessonWorkspaceInput(language=body.language), db)
        else:
            data = (
                project_data(db, existing)
                if existing
                else create_project(ProjectCreate(name=name, language=body.language), db)
            )
    else:
        data = (
            project_data(db, existing)
            if existing
            else create_project(ProjectCreate(name=name, language=body.language), db)
        )
    session = PracticeSession(id=uid(), problem_id=identity, project_id=data["id"], context=scope)
    db.add(session)
    db.commit()
    return {**data, "practice_session_id": session.id}


class SubmitInput(LearningContext):
    project_id: str = Field(max_length=64)
    session_id: str | None = Field(default=None, max_length=64)


def judge(db, p, project, scope="general", session=None):
    if p.data.get("languages") and project.language not in p.data["languages"]:
        raise HTTPException(422, "Choose a language supported by this exercise.")
    result = (
        execute_problem({"data": p.data}, project.language, project_data(db, project)["files"])
        if p.data.get("checker", "exact") != "exact"
        else execute(
            project.language,
            project_data(db, project)["files"],
            [{"stdin": t["stdin"], "expected": t["expected"]} for t in p.data["tests"]],
        )
    )
    return record_judgement(db, p, project, result, scope, session)


def record_judgement(db, p, project, result, scope="general", session=None, elapsed_seconds=None):
    """One result ledger for an inline lesson, standalone practice or interview."""
    passed = result.get("passed", False) and len(result.get("tests", [])) == len(p.data["tests"])
    result["question_hash"] = grading_signature(p.data)
    previous = db.scalar(
        select(ProblemAttempt.id).where(ProblemAttempt.problem_id == p.id, ProblemAttempt.status == "passed")
    )
    reward_key = (
        "unit-task:" + p.data["lesson_unit_id"] + ":" + p.data["lesson_task_id"]
        if p.data.get("lesson_unit_id")
        else "problem:" + p.id
    )
    reward_xp = 25 if p.data.get("lesson_unit_id") else 60
    xp = award(db, reward_key, reward_xp) if passed and not previous else 0
    for test, case in zip(result.get("tests", []), p.data["tests"]):
        if case["hidden"]:
            for key in ("stdin", "stdout", "stderr"):
                test.pop(key, None)
            test["stdout"] = "Hidden test output withheld"
            test["expected"] = None
            test["hidden"] = True
    hints = db.get(Preference, "hint:" + p.id)
    db.add(
        ProblemAttempt(
            id=uid(),
            problem_id=p.id,
            project_id=project.id,
            status="passed" if passed else "failed",
            result=result,
            hints_used=session.hints_used if session else hints.value["level"] if hints else 0,
        )
    )
    record(db, "problem", f"{'Solved' if passed else 'Attempted'} {p.title}", topic=p.topic, xp=xp, reference=p.id)
    result["xp_awarded"] = xp
    result["graded"] = True
    if session:
        session.elapsed_seconds = min(
            14400,
            max(0, int((datetime.now(timezone.utc) - datetime.fromisoformat(session.started_at)).total_seconds())),
        )
        session.state = "passed" if passed else "attempted"
        result["duration_seconds"] = session.elapsed_seconds
        result["hints_used"] = session.hints_used
        elapsed_seconds = session.elapsed_seconds
    elif elapsed_seconds is not None:
        result["duration_seconds"] = elapsed_seconds
    if p.data.get("lesson_unit_id"):
        unit = db.get(LessonUnit, p.data["lesson_unit_id"])
        task = (
            next((t for t in unit.content.get("code_tasks", []) if t["id"] == p.data["lesson_task_id"]), None)
            if unit
            else None
        )
        if unit and unit.publication_state == "published" and task and lesson_task_matches(p, unit, task):
            db.add(
                LearningEvidence(
                    id=uid(),
                    topic_id=unit.topic_id,
                    unit_id=unit.id,
                    stage="coding",
                    context=scope,
                    data={
                        "verified": True,
                        "passed": passed,
                        "task_id": task["id"],
                        "exercise_type": task["kind"],
                        "project_id": project.id,
                        "elapsed_seconds": elapsed_seconds,
                        "unit_revision": unit.revision,
                        "problem_id": p.id,
                    },
                )
            )
    for topic_id in db.scalars(select(ProblemTopic.topic_id).where(ProblemTopic.problem_id == p.id)):
        db.add(
            LearningEvidence(
                id=uid(),
                topic_id=topic_id,
                unit_id=None,
                stage="problem",
                context=scope,
                data={
                    "problem_id": p.id,
                    "passed": passed,
                    "verified": True,
                    "session_id": session.id if session else None,
                    "elapsed_seconds": elapsed_seconds,
                },
            )
        )
    db.merge(
        Revision(
            topic_id=p.topic,
            due_at=(datetime.now(timezone.utc) + timedelta(days=3 if passed else 1)).isoformat(),
            interval_days=3 if passed else 1,
            last_score=100 if passed else 0,
        )
    )
    return result


@router.post("/problems/{identity}/submit")
def submit(identity: str, body: SubmitInput, db: DB):
    p = require(db, Problem, identity)
    project = require(db, Project, body.project_id)
    scope = context_key(db, body)
    session = require(db, PracticeSession, body.session_id) if body.session_id else None
    if session and (session.problem_id != identity or session.project_id != project.id or session.context != scope):
        raise HTTPException(422, "Practice session does not match this problem, project and learning context.")
    result = judge(db, p, project, scope, session)
    db.commit()
    return result
