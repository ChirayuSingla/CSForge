from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database.session import get_db
from ..models.entities import LessonAttempt, Revision, Subject, Topic
from ..services.analytics import profile
from ..services.common import record, require, serialize, uid

router = APIRouter(prefix="/api")
DB = Annotated[Session, Depends(get_db)]


@router.get("/academy")
def academy(db: DB):
    scores = {p["id"]: p for p in profile(db)}
    completed = set(db.scalars(select(LessonAttempt.topic_id).where(LessonAttempt.score >= 80)))
    topics = [
        {
            "id": t.id,
            "title": t.title,
            "subject_id": t.subject_id,
            "level": t.level,
            "available": t.content.get("status") == "available",
            "score": scores.get(t.id, {}).get("score"),
            "completed": t.id in completed,
        }
        for t in db.scalars(select(Topic).order_by(Topic.position))
    ]
    return {
        "subjects": [serialize(s) for s in db.scalars(select(Subject).order_by(Subject.position))],
        "topics": topics,
    }


@router.get("/academy/{identity}")
def get_lesson(identity: str, db: DB):
    topic = require(db, Topic, identity)
    if topic.content.get("status") != "available":
        raise HTTPException(409, "This topic is on the curriculum roadmap; its lesson is not published yet.")
    data = serialize(topic)
    data["content"] = {
        **topic.content,
        "quiz": [{k: v for k, v in q.items() if k not in {"answer", "explanation"}} for q in topic.content["quiz"]],
    }
    data["attempts"] = [
        serialize(a)
        for a in db.scalars(
            select(LessonAttempt)
            .where(LessonAttempt.topic_id == identity)
            .order_by(LessonAttempt.created_at.desc())
            .limit(10)
        )
    ]
    return data


class AssessmentInput(BaseModel):
    answers: list[int] = Field(min_length=1, max_length=20)


@router.post("/academy/{identity}/assess")
def assess(identity: str, body: AssessmentInput, db: DB):
    topic = require(db, Topic, identity)
    questions = topic.content.get("quiz", [])
    if len(body.answers) != len(questions) or not questions:
        raise HTTPException(422, "Answer each exercise once")
    if any(a < 0 or a >= len(q["choices"]) for a, q in zip(body.answers, questions)):
        raise HTTPException(422, "Invalid answer choice")
    score = round(100 * sum(a == q["answer"] for a, q in zip(body.answers, questions)) / len(questions))
    previous_pass = db.scalar(
        select(LessonAttempt.id).where(LessonAttempt.topic_id == identity, LessonAttempt.score >= 80)
    )
    db.add(LessonAttempt(id=uid(), topic_id=identity, answers=body.answers, score=score))
    xp = 40 if score >= 80 and not previous_pass else 0
    record(db, "assessment", f"Assessed {topic.title} · {score}%", topic=identity, xp=xp, reference=identity)
    old = db.get(Revision, identity)
    interval = min(30, max(1, old.interval_days * 2)) if old and score >= 80 else (3 if score >= 80 else 1)
    due = (datetime.now(timezone.utc) + timedelta(days=interval)).isoformat()
    db.merge(Revision(topic_id=identity, due_at=due, interval_days=interval, last_score=score))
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
    }
