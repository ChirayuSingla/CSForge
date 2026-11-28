import json
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..database.session import get_db
from ..models.entities import DatabaseQueryAttempt, DatabaseWorkspace, LearningEvidence, LessonUnit, now
from ..modules.databases.executor import execute_mongo, execute_sql
from ..modules.databases.exercises import BY_ID, EXERCISES
from ..modules.learning.engine import award, context_key
from ..schemas.learning import LearningContext
from ..services.common import record, require, serialize, uid

router = APIRouter(prefix="/api/databases")
DB = Annotated[Session, Depends(get_db)]


@router.get("/exercises")
def exercises():
    return [{k: v for k, v in e.items() if k not in {"reference", "expected", "verify"}} for e in EXERCISES]


@router.post("/exercises/{identity}/solution")
def solution(identity: str):
    exercise = BY_ID.get(identity)
    if not exercise:
        raise HTTPException(404, "Database exercise not found.")
    return {"reference": exercise["reference"], "explanation": exercise["explanation"]}


@router.get("/workspaces")
def workspaces(db: DB):
    return [
        {k: v for k, v in serialize(w).items() if k != "snapshot"}
        for w in db.scalars(select(DatabaseWorkspace).order_by(DatabaseWorkspace.updated_at.desc()))
    ]


class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    kind: Literal["sql", "mongodb"]


@router.post("/workspaces", status_code=201)
def create(body: WorkspaceCreate, db: DB):
    row = DatabaseWorkspace(id=uid(), name=body.name, kind=body.kind, snapshot={})
    db.add(row)
    db.commit()
    return serialize(row)


@router.get("/workspaces/{identity}")
def workspace(identity: str, db: DB):
    row = require(db, DatabaseWorkspace, identity)
    return {
        **serialize(row),
        "history": [
            serialize(a)
            for a in db.scalars(
                select(DatabaseQueryAttempt)
                .where(DatabaseQueryAttempt.workspace_id == identity)
                .order_by(DatabaseQueryAttempt.created_at.desc())
                .limit(30)
            )
        ],
    }


class QueryInput(LearningContext):
    query: str = Field(min_length=1, max_length=30000)
    expected_revision: int = Field(ge=0)
    exercise_id: str | None = Field(default=None, max_length=80)
    unit_id: str | None = Field(default=None, max_length=120)
    elapsed_seconds: int = Field(default=0, ge=0, le=14400)


@router.post("/workspaces/{identity}/query")
def query(identity: str, body: QueryInput, db: DB):
    row = require(db, DatabaseWorkspace, identity)
    if row.revision != body.expected_revision:
        raise HTTPException(409, "This workspace changed. Reload it before running another query.")
    scope = context_key(db, body)
    exercise = BY_ID.get(body.exercise_id) if body.exercise_id else None
    if body.exercise_id and (not exercise or exercise["kind"] != row.kind):
        raise HTTPException(422, "Select an exercise matching this database engine.")
    lesson = require(db, LessonUnit, body.unit_id) if body.unit_id else None
    if lesson and lesson.publication_state != "published":
        raise HTTPException(404, "This lesson revision has not passed publication review.")
    if lesson and (not exercise or exercise["id"] not in lesson.content.get("database_exercises", [])):
        raise HTTPException(422, "This exercise does not belong to the selected lesson.")
    parsed = body.query
    if row.kind == "mongodb":
        try:
            parsed = json.loads(body.query)
        except ValueError:
            raise HTTPException(422, "MongoDB commands must be a JSON operation object. JavaScript is not evaluated.")
    # Grade against a clean fixture, never a learner's modified personal dataset.
    result = (execute_sql if row.kind == "sql" else execute_mongo)(
        {} if exercise else row.snapshot, parsed, exercise["verify"] if exercise else None
    )
    state = result.pop("snapshot", None)
    grade = result.pop("grade", None)
    if exercise:
        actual = grade["rows"] if row.kind == "sql" and isinstance(grade, dict) else grade
        if actual is None:
            actual = result.get("rows", [])
        passed = bool(result.get("ok")) and actual == exercise["expected"]
        result.update(
            {
                "graded": True,
                "passed": passed,
                "fixture": "Fresh sample dataset; personal workspace preserved.",
                "feedback": exercise["explanation"],
                "xp_awarded": award(db, "database-exercise:" + exercise["id"], 20) if passed else 0,
            }
        )
        db.add(
            LearningEvidence(
                id=uid(),
                topic_id=lesson.topic_id if lesson else exercise["topic"],
                unit_id=lesson.id if lesson else None,
                stage="database",
                context=scope,
                data={
                    "verified": True,
                    "passed": passed,
                    "exercise_id": exercise["id"],
                    "elapsed_seconds": body.elapsed_seconds,
                    **({"unit_revision": lesson.revision} if lesson else {}),
                },
            )
        )
        record(
            db,
            "database-practice",
            exercise["title"] + " · " + ("passed" if passed else "needs revision"),
            topic=exercise["topic"],
            xp=result["xp_awarded"],
            reference=exercise["id"],
        )
    elif result.get("ok"):
        # Compare-and-swap prevents two tabs overwriting each other's saved data.
        changed = db.execute(
            update(DatabaseWorkspace)
            .where(DatabaseWorkspace.id == identity, DatabaseWorkspace.revision == body.expected_revision)
            .values(snapshot=state, revision=body.expected_revision + 1, updated_at=now())
        )
        if not changed.rowcount:
            db.rollback()
            raise HTTPException(409, "Another query changed this workspace. Reload and retry.")
    result["revision"] = body.expected_revision + (1 if not exercise and result.get("ok") else 0)
    db.add(
        DatabaseQueryAttempt(
            id=uid(),
            workspace_id=identity,
            exercise_id=body.exercise_id,
            query=body.query,
            result=result,
            context=scope,
        )
    )
    db.commit()
    return result


class ResetInput(BaseModel):
    expected_revision: int = Field(ge=0)


@router.post("/workspaces/{identity}/reset")
def reset(identity: str, body: ResetInput, db: DB):
    require(db, DatabaseWorkspace, identity)
    result = db.execute(
        update(DatabaseWorkspace)
        .where(DatabaseWorkspace.id == identity, DatabaseWorkspace.revision == body.expected_revision)
        .values(snapshot={}, revision=body.expected_revision + 1, updated_at=now())
    )
    if not result.rowcount:
        raise HTTPException(409, "Reload the workspace before resetting it.")
    db.commit()
    return {"reset": True, "revision": body.expected_revision + 1}
