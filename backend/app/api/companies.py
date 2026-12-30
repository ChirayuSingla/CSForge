from datetime import date, datetime, timedelta
from typing import Annotated, Literal
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database.session import get_db
from ..models.entities import Company, LessonUnit, PlannerTask, Preference, Problem, ProblemTopic, Topic
from ..services.analytics import profile
from ..services.common import all_rows, require, serialize, uid

router = APIRouter(prefix="/api")
DB = Annotated[Session, Depends(get_db)]


def preparation_topics(db):
    """Build the shared topic summaries once per request, including after an edit."""
    scores = {p["id"]: p["score"] for p in profile(db)}
    published = select(LessonUnit.topic_id).where(LessonUnit.publication_state == "published")
    topics = {
        identity: {
            "id": identity,
            "title": title,
            "score": scores.get(identity),
            "available": available,
            "problems": [],
        }
        for identity, title, available in db.execute(select(Topic.id, Topic.title, Topic.id.in_(published)))
    }
    links = (
        select(ProblemTopic.topic_id, Problem.id, Problem.title, Problem.difficulty)
        .join(Problem, ProblemTopic.problem_id == Problem.id)
        .order_by(Problem.title, Problem.id)
    )
    for topic_id, identity, title, difficulty in db.execute(links):
        topics[topic_id]["problems"].append({"id": identity, "title": title, "difficulty": difficulty})
    return topics


def company_data(company, topics):
    priorities = company.data.get("priorities", [])
    roadmap = [topics[key] for key in priorities if key in topics]
    roadmap.sort(key=lambda x: x["score"] if x["score"] is not None else -1)
    scores = [t["score"] for t in roadmap if t["score"] is not None]
    return {
        **serialize(company),
        "roadmap": roadmap,
        "readiness": round(sum(scores) / len(priorities)) if priorities else 0,
        "assessed": len(scores),
        "score_explanation": "Equal-weight average of the last-three-assessment proficiency for selected preparation topics. Unassessed topics count as zero. This is coverage of your personal study plan, not a hiring prediction.",
    }


@router.get("/companies")
def companies(db: DB):
    topics = preparation_topics(db)
    return [company_data(c, topics) for c in all_rows(db, Company)]


class TargetInput(BaseModel):
    targeted: bool


@router.patch("/companies/{identity}/target")
def target(identity: str, body: TargetInput, db: DB):
    c = require(db, Company, identity)
    c.targeted = body.targeted
    db.commit()
    return company_data(c, preparation_topics(db))


class CompanyInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    role: str = Field(default="Software engineering · personal target", max_length=200)
    source: str | None = Field(default=None, max_length=2000)
    source_date: date | None = None
    reliability: Literal[
        "Preparation template · no verified hiring claims",
        "User-provided official reference · not independently verified",
        "User-reported experience · anecdotal",
    ] = "Preparation template · no verified hiring claims"
    requirements: str = Field(default="Not verified for a specific role.", max_length=8000)
    rounds: str = Field(default="Not verified.", max_length=8000)
    notes: str = Field(default="", max_length=20000)
    priorities: list[str] = Field(min_length=1, max_length=30)

    @field_validator("source")
    @classmethod
    def source_url(cls, value):
        if value:
            parsed = urlparse(value)
            if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username:
                raise ValueError("Source must be a public HTTP(S) reference URL")
        return value


def validated_data(body, db):
    if len(set(body.priorities)) != len(body.priorities):
        raise HTTPException(422, "Preparation topics must be unique")
    for topic in body.priorities:
        require(db, Topic, topic)
    return {
        **body.model_dump(mode="json", exclude={"name"}),
        "verified_at": None,
        "overview": f"Personal preparation workspace for {body.name}.",
        "priority_basis": "User-selected personal preparation priorities; these are not verified company hiring frequencies or requirements.",
    }


@router.post("/companies", status_code=201)
def add_company(body: CompanyInput, db: DB):
    row = Company(id=uid(), name=body.name, data=validated_data(body, db))
    db.add(row)
    db.commit()
    return company_data(row, preparation_topics(db))


@router.put("/companies/{identity}")
def edit_company(identity: str, body: CompanyInput, db: DB):
    row = require(db, Company, identity)
    row.name = body.name
    row.data = validated_data(body, db)
    db.commit()
    return company_data(row, preparation_topics(db))


@router.post("/companies/{identity}/plan")
def schedule(identity: str, db: DB):
    company = require(db, Company, identity)
    data = company_data(company, preparation_topics(db))
    pref = db.get(Preference, "general")
    zone = ZoneInfo(pref.value.get("timezone", "Asia/Kolkata") if pref else "Asia/Kolkata")
    today = datetime.now(zone).date()
    existing = set(db.execute(select(PlannerTask.date, PlannerTask.title)))
    count = 0
    available = (t for t in data["roadmap"] if t["available"])
    for i, topic in enumerate(available):
        day = str(today + timedelta(days=i))
        title = f"{company.name} prep: {topic['title']}"[:200]
        if (day, title) not in existing:
            db.add(PlannerTask(id=uid(), title=title, date=day, minutes=25))
            existing.add((day, title))
            count += 1
    company.targeted = True
    db.commit()
    return {
        "scheduled": count,
        "message": "One 25-minute study block per available topic, starting today. Duplicate blocks were skipped.",
    }
