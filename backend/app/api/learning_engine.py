import copy
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import or_, select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session

from ..database.session import get_db
from ..models.entities import (
    CourseModule,
    LearningEvidence,
    LessonAttempt,
    LessonUnit,
    Problem,
    ProblemTopic,
    Project,
    ProjectFile,
    Revision,
    Run,
    Subject,
    Topic,
    TopicPlacement,
    now,
)
from ..modules.code_execution.runner import execute
from ..modules.code_execution.runtimes import LANGUAGES
from ..modules.databases.exercises import BY_ID
from ..modules.learning.engine import award, context_key, coverage_report, public_content, topic_progress
from ..modules.leetcode.bank import matching_lesson_problem
from ..modules.leetcode.judging import execute_problem
from ..schemas.learning import EvidenceInput, LearningContext, UnitAssessment
from ..schemas.projects import FileInput, Language, ProjectUpdate
from ..services.common import all_rows, record, require, serialize, uid
from .projects import project_data, snapshot

router = APIRouter(prefix="/api/learning")
DB = Annotated[Session, Depends(get_db)]


def published_unit(db, identity):
    row = require(db, LessonUnit, identity)
    if row.publication_state != "published":
        raise HTTPException(404, "This lesson revision has not passed publication review.")
    return row


@router.get("/catalog")
def catalog(db: DB):
    report = coverage_report(db)
    coverage = {row["id"]: row for row in report["rows"]}
    placements = {p.topic_id: p for p in all_rows(db, TopicPlacement)}
    modules = {m.id: m for m in all_rows(db, CourseModule)}
    topics = []
    for topic in all_rows(db, Topic):
        placement = placements.get(topic.id)
        topics.append(
            {
                "id": topic.id,
                "title": topic.title,
                "subject_id": topic.subject_id,
                **coverage[topic.id],
                **(
                    {
                        "module_id": placement.module_id,
                        "tier": modules[placement.module_id].tier,
                        "subtopics": placement.subtopics,
                        "position": placement.position,
                    }
                    if placement
                    else {"module_id": None, "tier": "beginner", "subtopics": [], "position": topic.position}
                ),
            }
        )
    return {
        "subjects": [serialize(s) for s in db.scalars(select(Subject).order_by(Subject.position))],
        "modules": [serialize(m) for m in db.scalars(select(CourseModule).order_by(CourseModule.position))],
        "topics": topics,
        "coverage": {k: v for k, v in report.items() if k != "rows"},
    }


@router.get("/coverage")
def coverage(db: DB):
    return coverage_report(db)


@router.get("/topics/{identity}")
def topic(
    identity: str,
    db: DB,
    company_id: str | None = Query(default=None, max_length=64),
    role: str = Query(default="Software engineering", min_length=1, max_length=200),
):
    scope = context_key(db, LearningContext(company_id=company_id, role=role))
    row = require(db, Topic, identity)
    placement = db.get(TopicPlacement, identity)
    units = db.scalars(
        select(LessonUnit)
        .where(LessonUnit.topic_id == identity, LessonUnit.publication_state == "published")
        .order_by(LessonUnit.position)
    ).all()
    links = db.scalars(select(ProblemTopic.problem_id).where(ProblemTopic.topic_id == identity)).all()
    return {
        "id": row.id,
        "title": row.title,
        "subject_id": row.subject_id,
        "placement": serialize(placement) if placement else None,
        "units": [
            {
                "id": u.id,
                "title": u.title,
                "tier": u.tier,
                "revision": u.revision,
                "schema_version": u.content.get("schema_version", 1),
                "summary": u.content.get(
                    "summary", "Preserved introductory lesson. The full content-depth upgrade is pending."
                ),
            }
            for u in units
        ],
        "practice": [
            {"id": p.id, "title": p.title, "difficulty": p.difficulty, "pattern": p.pattern}
            for p in all_rows(db, Problem)
            if p.id in links
        ],
        "embedded_practice": [
            {
                "unit_id": u.id,
                "task_id": t["id"],
                "title": t["title"],
                "kind": t["kind"],
                "problem_id": p.id if (p := matching_lesson_problem(db, u, t)) else None,
            }
            for u in units
            for t in u.content.get("code_tasks", [])
        ]
        + [
            {"unit_id": u.id, "task_id": identity, "title": BY_ID[identity]["title"], "kind": BY_ID[identity]["kind"]}
            for u in units
            for identity in u.content.get("database_exercises", [])
            if identity in BY_ID
        ],
        "publication": next(r for r in coverage_report(db)["rows"] if r["id"] == identity),
        "progress": topic_progress(db, identity, scope),
    }


@router.get("/units/{identity}")
def get_unit(
    identity: str,
    db: DB,
    company_id: str | None = Query(default=None, max_length=64),
    role: str = Query(default="Software engineering", min_length=1, max_length=200),
):
    scope = context_key(db, LearningContext(company_id=company_id, role=role))
    row = published_unit(db, identity)
    content = public_content(row.content)
    for private, public in zip(row.content.get("code_tasks", []), content.get("code_tasks", [])):
        canonical = matching_lesson_problem(db, row, private)
        if canonical:
            public["problem_id"] = canonical.id
    evidence = db.scalars(
        select(LearningEvidence)
        .where(LearningEvidence.unit_id == identity)
        .order_by(LearningEvidence.created_at.desc())
        .limit(100)
    ).all()
    own_questions = [task["problem_id"] for task in content.get("code_tasks", []) if task.get("problem_id")]
    topic_questions = select(ProblemTopic.problem_id).where(ProblemTopic.topic_id == row.topic_id)
    practice_questions = [
        dict(item._mapping)
        for item in db.execute(
            select(Problem.id, Problem.title, Problem.difficulty).where(
                or_(Problem.id.in_(content.get("practice", [])), Problem.id.in_(topic_questions)),
                Problem.id.not_in(own_questions),
            )
        )
    ]
    difficulty_order = {"Easy": 0, "Medium": 1, "Hard": 2}
    practice_questions.sort(key=lambda item: (difficulty_order[item["difficulty"]], item["title"].casefold()))
    return {
        **serialize(row),
        "content": content,
        "practice_questions": practice_questions,
        "progress": topic_progress(db, row.topic_id, scope),
        "evidence": [serialize(e) for e in evidence],
        "context": scope,
    }


@router.post("/units/{identity}/evidence")
def evidence(identity: str, body: EvidenceInput, db: DB):
    row = published_unit(db, identity)
    scope = context_key(db, body)
    db.add(
        LearningEvidence(
            id=uid(),
            topic_id=row.topic_id,
            unit_id=identity,
            stage=body.stage,
            context=scope,
            data={"reflection": body.reflection, "verified": False, "unit_revision": row.revision},
        )
    )
    db.commit()
    return {"saved": True, "xp_awarded": 0, "progress": topic_progress(db, row.topic_id, scope)}


@router.post("/units/{identity}/assess")
def assess_unit(identity: str, body: UnitAssessment, db: DB):
    row = published_unit(db, identity)
    scope = context_key(db, body)
    questions = row.content.get("quiz", [])
    if len(body.answers) != len(questions) or any(
        a < 0 or a >= len(q["choices"]) for a, q in zip(body.answers, questions)
    ):
        raise HTTPException(422, "Answer every exercise with a valid choice.")
    score = round(100 * sum(a == q["answer"] for a, q in zip(body.answers, questions)) / len(questions))
    db.add(LessonAttempt(id=uid(), topic_id=row.topic_id, answers=body.answers, score=score))
    db.add(
        LearningEvidence(
            id=uid(),
            topic_id=row.topic_id,
            unit_id=identity,
            stage="assessment",
            context=scope,
            data={
                "score": score,
                "verified": True,
                "elapsed_seconds": body.elapsed_seconds,
                "unit_revision": row.revision,
            },
        )
    )
    xp = award(db, "unit-assessment:" + identity, 40) if score >= 80 else 0
    record(db, "assessment", f"{row.title} · {score}%", topic=row.topic_id, xp=xp, reference=identity)
    old = db.get(Revision, row.topic_id)
    interval = min(30, old.interval_days * 2) if old and score >= 80 else (3 if score >= 80 else 1)
    due = (datetime.now(timezone.utc) + timedelta(days=interval)).isoformat()
    db.merge(Revision(topic_id=row.topic_id, due_at=due, interval_days=interval, last_score=score))
    db.commit()
    return {
        "score": score,
        "passed": score >= 80,
        "xp_awarded": xp,
        "revision_due": due,
        "feedback": [
            {"correct": a == q["answer"], "answer": q["answer"], "explanation": q["explanation"]}
            for a, q in zip(body.answers, questions)
        ],
        "progress": topic_progress(db, row.topic_id, scope),
    }


def get_task(db, identity, task_id):
    row = published_unit(db, identity)
    task = next((t for t in row.content.get("code_tasks", []) if t["id"] == task_id), None)
    if not task:
        raise HTTPException(404, "Coding exercise not found in this unit.")
    return row, task


@router.get("/units/{identity}/tasks/{task_id}/solution")
def task_solution(identity: str, task_id: str, db: DB):
    _row, task = get_task(db, identity, task_id)
    return {"reference": task.get("reference", {}), "explanation": task["feedback"]}


class WorkspaceInput(BaseModel):
    language: Language = "python"


@router.post("/units/{identity}/tasks/{task_id}/workspace")
def exercise_workspace(identity: str, task_id: str, body: WorkspaceInput, db: DB):
    row, task = get_task(db, identity, task_id)
    if body.language not in task["starter"]:
        raise HTTPException(422, "Choose a language supported by this authored exercise.")
    name = ("Lesson · " + identity + " · " + task_id)[:100]
    stable_id = "lesson-" + hashlib.sha256((identity + "\0" + task_id + "\0" + body.language).encode()).hexdigest()[:32]
    project = db.get(Project, stable_id)
    if not project:
        # Preserve projects made before deterministic workspace IDs were added.
        project = db.scalar(
            select(Project)
            .where(Project.name == name, Project.language == body.language)
            .order_by(Project.updated_at.desc())
        )
    if not project:
        created = db.execute(
            insert(Project)
            .values(id=stable_id, name=name, language=body.language, created_at=now(), updated_at=now())
            .on_conflict_do_nothing(index_elements=["id"])
        )
        if created.rowcount:
            db.add(
                ProjectFile(
                    id=uid(),
                    project_id=stable_id,
                    path=LANGUAGES[body.language]["file"],
                    content=task["starter"][body.language],
                )
            )
        db.commit()
        project = require(db, Project, stable_id)
    return project_data(db, project)


class ExerciseRun(LearningContext):
    project_id: str = Field(max_length=64)
    files: list[FileInput] = Field(min_length=1, max_length=30)
    submit: bool = False
    elapsed_seconds: int = Field(default=0, ge=0, le=14400)


@router.post("/units/{identity}/tasks/{task_id}/run")
def run_exercise(identity: str, task_id: str, body: ExerciseRun, db: DB):
    row, task = get_task(db, identity, task_id)
    scope = context_key(db, body)
    project = require(db, Project, body.project_id)
    if project.language not in task["starter"]:
        raise HTTPException(422, "Unsupported exercise language.")
    ProjectUpdate(name=project.name, files=body.files)
    files = [f.model_dump() for f in body.files]
    cases = task["tests"] if body.submit else [t for t in task["tests"] if not t.get("hidden")]
    result = (
        execute_problem({"data": {**task, "tests": cases}}, project.language, files)
        if task.get("checker") == "json"
        else execute(project.language, files, [{"stdin": t["stdin"], "expected": t["expected"]} for t in cases])
    )
    passed = bool(result.get("passed")) and len(result.get("tests", [])) == len(cases)
    # Save the exact submitted source, retaining the previous saved version.
    snapshot(db, project, "Before lesson exercise run")
    project.updated_at = now()
    existing = {f.path: f for f in db.scalars(select(ProjectFile).where(ProjectFile.project_id == project.id))}
    for file in body.files:
        if file.path in existing:
            existing.pop(file.path).content = file.content
        else:
            db.add(ProjectFile(id=uid(), project_id=project.id, **file.model_dump()))
    for file in existing.values():
        db.delete(file)
    canonical = matching_lesson_problem(db, row, task)
    shared = None
    if body.submit and canonical:
        from .practice import record_judgement

        shared = record_judgement(
            db, canonical, project, copy.deepcopy(result), scope, elapsed_seconds=body.elapsed_seconds
        )
    for outcome, case in zip(result.get("tests", []), cases):
        if case.get("hidden"):
            for key in ("stdin", "stdout", "stderr", "expected"):
                outcome.pop(key, None)
            outcome["hidden"] = True
    result["graded"] = body.submit
    result["feedback"] = (
        task["feedback"] if body.submit else "Samples only. Submit all tests to record verified practice."
    )
    xp = (
        shared["xp_awarded"]
        if shared
        else award(db, "unit-task:" + identity + ":" + task_id, 25)
        if body.submit and passed
        else 0
    )
    result["xp_awarded"] = xp
    db.add(Run(id=uid(), project_id=project.id, result=result))
    if body.submit and shared is None:
        db.add(
            LearningEvidence(
                id=uid(),
                topic_id=row.topic_id,
                unit_id=row.id,
                stage="coding",
                context=scope,
                data={
                    "verified": True,
                    "passed": passed,
                    "task_id": task_id,
                    "exercise_type": task["kind"],
                    "project_id": project.id,
                    "elapsed_seconds": body.elapsed_seconds,
                    "unit_revision": row.revision,
                },
            )
        )
        record(
            db,
            "lesson-practice",
            f"{row.title} · {'passed' if passed else 'needs revision'}",
            topic=row.topic_id,
            xp=xp,
            reference=row.id,
        )
    db.commit()
    return result


class ExampleRun(BaseModel):
    index: int = Field(ge=0, le=20)


@router.post("/units/{identity}/examples/run")
def run_example(identity: str, body: ExampleRun, db: DB):
    row = published_unit(db, identity)
    implementations = row.content.get("implementations", [])
    if body.index >= len(implementations):
        raise HTTPException(404, "Example not found.")
    code = implementations[body.index]
    if code["language"] not in LANGUAGES:
        raise HTTPException(422, "Open this example in its database playground.")
    return execute_problem(
        {
            "data": {
                "checker": code.get("checker", "exact"),
                "tests": [{"stdin": code.get("stdin", ""), "expected": code.get("expected")}],
            }
        },
        code["language"],
        [{"path": code["filename"], "content": code["code"]}],
    )
