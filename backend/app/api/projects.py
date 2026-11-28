from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import Field
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ..database.session import get_db
from ..models.entities import CodeVersion, Project, ProjectFile, Run, now
from ..modules.code_execution.runner import execute
from ..modules.code_execution.runtimes import LANGUAGES, runtime_status
from ..modules.leetcode.judging import accepted, execute_problem
from ..schemas.projects import FileInput, ProjectCreate, ProjectUpdate, RunInput
from ..services.common import record, require, serialize, uid

router = APIRouter(prefix="/api")
DB = Annotated[Session, Depends(get_db)]


def project_data(db, project):
    return {
        **serialize(project),
        "files": [serialize(f) for f in db.scalars(select(ProjectFile).where(ProjectFile.project_id == project.id))],
    }


def snapshot(db, project, reason):
    db.add(CodeVersion(id=uid(), project_id=project.id, files=project_data(db, project)["files"], reason=reason))


@router.get("/runtimes")
def runtimes(refresh: bool = False):
    return runtime_status(refresh)


@router.get("/projects")
def projects(db: DB):
    return [serialize(p) for p in db.scalars(select(Project).order_by(Project.updated_at.desc()))]


@router.post("/projects", status_code=201)
def create_project(body: ProjectCreate, db: DB):
    project = Project(id=uid(), **body.model_dump())
    db.add(project)
    db.flush()
    lang = LANGUAGES[body.language]
    db.add(ProjectFile(id=uid(), project_id=project.id, path=lang["file"], content=lang["template"]))
    record(db, "project", f"Created {project.name}", reference=project.id)
    db.commit()
    return project_data(db, project)


@router.get("/projects/{identity}")
def get_project(identity: str, db: DB):
    return project_data(db, require(db, Project, identity))


@router.put("/projects/{identity}")
def save_project(identity: str, body: ProjectUpdate, db: DB):
    project = require(db, Project, identity)
    snapshot(db, project, "Before save")
    db.execute(delete(ProjectFile).where(ProjectFile.project_id == identity))
    for file in body.files:
        db.add(ProjectFile(id=uid(), project_id=identity, **file.model_dump()))
    project.name = body.name
    project.updated_at = now()
    db.commit()
    return project_data(db, project)


@router.delete("/projects/{identity}")
def delete_project(identity: str, db: DB):
    db.delete(require(db, Project, identity))
    db.commit()
    return {"deleted": True}


@router.get("/projects/{identity}/history")
def history(identity: str, db: DB):
    require(db, Project, identity)
    return [
        serialize(v)
        for v in db.scalars(
            select(CodeVersion)
            .where(CodeVersion.project_id == identity)
            .order_by(CodeVersion.created_at.desc())
            .limit(25)
        )
    ]


@router.post("/projects/{identity}/run")
def run_project(identity: str, body: RunInput, db: DB):
    project = require(db, Project, identity)
    files = [f.model_dump() for f in body.files] if body.files else project_data(db, project)["files"]
    tests = [t.model_dump() for t in body.tests]
    result = (
        execute(project.language, files, tests, body.standard)
        if body.checker == "exact"
        else execute_problem(
            {"data": {"tests": tests, "checker": body.checker}}, project.language, files, body.standard
        )
    )
    db.add(Run(id=uid(), project_id=identity, result=result))
    record(db, "run", f"Ran {project.name}", reference=identity)
    db.commit()
    return result


@router.get("/projects/{identity}/runs")
def runs(identity: str, db: DB):
    require(db, Project, identity)
    return [
        serialize(r)
        for r in db.scalars(select(Run).where(Run.project_id == identity).order_by(Run.created_at.desc()).limit(20))
    ]


class ComparisonInput(RunInput):
    original: list[FileInput] = Field(min_length=1, max_length=30)
    proposed: list[FileInput] = Field(min_length=1, max_length=30)


@router.post("/projects/{identity}/compare")
def compare(identity: str, body: ComparisonInput, db: DB):
    project = require(db, Project, identity)
    tests = [test.model_dump() for test in body.tests]

    def run(files):
        files = [f.model_dump() for f in files]
        return (
            execute(project.language, files, tests, body.standard)
            if body.checker == "exact"
            else execute_problem(
                {"data": {"tests": tests, "checker": body.checker}}, project.language, files, body.standard
            )
        )

    original = run(body.original)
    optimized = run(body.proposed)
    original_tests, proposed_tests = original.get("tests", []), optimized.get("tests", [])
    equivalent = len(original_tests) == len(proposed_tests) == len(tests) and all(
        first.get("passed")
        and second.get("passed")
        and (
            first.get("stdout", "").strip() == second.get("stdout", "").strip()
            if body.checker == "exact"
            else (
                case["expected"] is not None
                or accepted("json", case["stdin"], first.get("stdout", ""), second.get("stdout", ""))
            )
        )
        for first, second, case in zip(original_tests, proposed_tests, tests)
    )
    regression = bool(original.get("passed") and not equivalent)
    result = {
        "comparison": {"original": original, "optimized": optimized},
        "equivalent_on_tests": equivalent,
        "regression_detected": regression,
        "explanation": "Both versions completed and satisfy the selected output checks on these tests. This does not prove general equivalence."
        if equivalent
        else "A version failed or produced different output. Inspect these cases before applying changes.",
    }
    db.add(Run(id=uid(), project_id=identity, result=result))
    record(db, "comparison", f"Compared versions of {project.name}", reference=identity)
    db.commit()
    return result
