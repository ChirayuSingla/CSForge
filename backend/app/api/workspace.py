from datetime import date
from typing import Annotated, Literal
from urllib.parse import quote
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import case, func, literal, select, union_all
from sqlalchemy.orm import Session

from ..database.session import get_db
from ..models.entities import Bookmark, Company, Note, PlannerTask, Preference, Problem, Project, Topic, now
from ..services.analytics import dashboard
from ..services.common import all_rows, require, serialize, uid

router = APIRouter(prefix="/api")
DB = Annotated[Session, Depends(get_db)]
DEFAULTS = {
    "name": "Learner",
    "daily_xp_goal": 80,
    "weekly_problem_goal": 5,
    "theme": "dark",
    "hint_first": True,
    "timezone": "Asia/Kolkata",
}


class Settings(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    daily_xp_goal: int = Field(ge=10, le=5000)
    weekly_problem_goal: int = Field(ge=1, le=100)
    theme: Literal["dark", "light"]
    hint_first: bool
    timezone: str = "Asia/Kolkata"

    @field_validator("timezone")
    @classmethod
    def valid_zone(cls, value):
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError:
            raise ValueError("Unknown IANA timezone")
        return value


@router.get("/settings")
def settings(db: DB):
    row = db.get(Preference, "general")
    return {**DEFAULTS, **(row.value if row else {})}


@router.put("/settings")
def save_settings(body: Settings, db: DB):
    db.merge(Preference(key="general", value=body.model_dump()))
    db.commit()
    return body


@router.get("/dashboard")
def get_dashboard(db: DB):
    return dashboard(db)


class TaskInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    date: date
    minutes: int = Field(ge=5, le=240)


@router.post("/planner", status_code=201)
def add_task(body: TaskInput, db: DB):
    row = PlannerTask(id=uid(), **{**body.model_dump(), "date": str(body.date)})
    db.add(row)
    db.commit()
    return serialize(row)


class Toggle(BaseModel):
    completed: bool


@router.patch("/planner/{identity}")
def toggle_task(identity: str, body: Toggle, db: DB):
    row = require(db, PlannerTask, identity)
    row.completed = body.completed
    db.commit()
    return serialize(row)


@router.delete("/planner/{identity}")
def delete_task(identity: str, db: DB):
    db.delete(require(db, PlannerTask, identity))
    db.commit()
    return {"deleted": True}


class NoteInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(max_length=100_000)


@router.get("/notes")
def notes(db: DB):
    return [serialize(n) for n in all_rows(db, Note)]


@router.put("/notes/{identity}")
def save_note(identity: str, body: NoteInput, db: DB):
    if len(identity) > 64:
        raise HTTPException(422, "Invalid note id")
    row = Note(id=identity, **body.model_dump(), updated_at=now())
    db.merge(row)
    db.commit()
    return serialize(row)


@router.delete("/notes/{identity}")
def delete_note(identity: str, db: DB):
    db.delete(require(db, Note, identity))
    db.commit()
    return {"deleted": True}


@router.get("/bookmarks")
def bookmarks(db: DB):
    return [serialize(b) for b in all_rows(db, Bookmark)]


class BookmarkInput(BaseModel):
    kind: Literal["problem", "topic"]
    reference: str


@router.post("/bookmarks")
def bookmark(body: BookmarkInput, db: DB):
    require(db, Problem if body.kind == "problem" else Topic, body.reference)
    existing = db.scalar(select(Bookmark).where(Bookmark.kind == body.kind, Bookmark.reference == body.reference))
    if existing:
        db.delete(existing)
        saved = False
    else:
        db.add(Bookmark(id=uid(), **body.model_dump()))
        saved = True
    db.commit()
    return {"saved": saved}


@router.get("/search")
def search(db: DB, q: str = ""):
    if len(q.strip()) < 2:
        return []
    query = q.strip().lower()[:100]
    sources = [
        (Topic.id, Topic.title, "Lesson", "/academy/"),
        (Problem.id, Problem.title, "Problem", "/practice/"),
        (Company.id, Company.name, "Company", "/companies?company="),
        (Project.id, Project.name, "Project", "/lab?project="),
    ]
    entries = union_all(
        *[
            select(
                identity.label("id"), title.label("title"), literal(kind).label("kind"), literal(route).label("route")
            )
            for identity, title, kind, route in sources
        ]
    ).subquery()
    title = func.unicode_lower(entries.c.title)
    position = func.instr(title, query)
    rank = case((title == query, 0), (position == 1, 1), else_=2)
    matches = select(entries).where(position > 0).order_by(rank, title, entries.c.kind, entries.c.id).limit(25)
    return [
        {"id": identity, "title": name, "kind": kind, "href": route + quote(identity, safe="")}
        for identity, name, kind, route in db.execute(matches)
    ]
