from datetime import date, datetime, timedelta
from typing import Annotated, Literal
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from ..database.session import get_db
from ..models.entities import Company, LessonUnit, PlannerTask, Preference, Problem, ProblemTopic, Topic
from ..services.analytics import profile
from ..services.common import all_rows, require, serialize, uid

router = APIRouter(prefix="/api")
DB = Annotated[Session, Depends(get_db)]


def company_data(db, company):
    scores = {p["id"]: p["score"] for p in profile(db)}
    priorities = company.data.get("priorities", [])
    roadmap = []
    published_topics = {u.topic_id for u in all_rows(db, LessonUnit) if u.publication_state == "published"}
    mappings = {}
    for link in all_rows(db, ProblemTopic):
        mappings.setdefault(link.topic_id, set()).add(link.problem_id)
    problems = all_rows(db, Problem)
    for identity in priorities:
        topic = db.get(Topic, identity)
        if topic:
            roadmap.append(
                {
                    "id": identity,
                    "title": topic.title,
                    "score": scores.get(identity),
                    "available": identity in published_topics,
                    "problems": [
                        {"id": p.id, "title": p.title, "difficulty": p.difficulty}
                        for p in problems
                        if p.id in mappings.get(identity, set())
                    ],
                }
            )
    roadmap.sort(key=lambda x: x["score"] if x["score"] is not None else -1)
    score = round(sum(scores.get(t, 0) for t in priorities) / len(priorities)) if priorities else 0
    return {
        **serialize(company),
        "roadmap": roadmap,
        "readiness": score,
        "assessed": sum(t in scores for t in priorities),
        "score_explanation": "Equal-weight average of the last-three-assessment proficiency for selected preparation topics. Unassessed topics count as zero. This is coverage of your personal study plan, not a hiring prediction.",
    }


@router.get("/companies")
def companies(db: DB):
    return [company_data(db, c) for c in all_rows(db, Company)]


class TargetInput(BaseModel):
    targeted: bool


@router.patch("/companies/{identity}/target")
def target(identity: str, body: TargetInput, db: DB):
    c = require(db, Company, identity)
    c.targeted = body.targeted
    db.commit()
    return company_data(db, c)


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
    return company_data(db, row)


@router.put("/companies/{identity}")
def edit_company(identity: str, body: CompanyInput, db: DB):
    row = require(db, Company, identity)
    row.name = body.name
    row.data = validated_data(body, db)
    db.commit()
    return company_data(db, row)


@router.post("/companies/{identity}/plan")
def schedule(identity: str, db: DB):
    company = require(db, Company, identity)
    data = company_data(db, company)
    pref = db.get(Preference, "general")
    zone = ZoneInfo(pref.value.get("timezone", "Asia/Kolkata") if pref else "Asia/Kolkata")
    today = datetime.now(zone).date()
    existing = {(t.date, t.title) for t in all_rows(db, PlannerTask)}
    count = 0
    for i, topic in enumerate(data["roadmap"]):
        if not topic["available"]:
            continue
        day = str(today + timedelta(days=i))
        title = f"{company.name} prep: {topic['title']}"
        if (day, title) not in existing:
            db.add(PlannerTask(id=uid(), title=title[:200], date=day, minutes=25))
            count += 1
    company.targeted = True
    db.commit()
    return {
        "scheduled": count,
        "message": "One 25-minute study block per available topic, starting today. Duplicate blocks were skipped.",
    }
