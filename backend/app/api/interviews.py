from datetime import datetime, timedelta, timezone
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..database.session import get_db
from ..models.entities import Interview, Problem, Project, Topic, now
from ..modules.ai.provider import ask
from ..modules.interviews.questions import QUESTIONS
from ..services.common import all_rows, record, require, serialize, uid
from .practice import SubmitInput, judge

router = APIRouter(prefix="/api")
DB = Annotated[Session, Depends(get_db)]


def expired(session):
    return datetime.now(timezone.utc) > datetime.fromisoformat(session.created_at) + timedelta(
        minutes=session.duration_minutes
    )


@router.get("/interviews")
def interviews(db: DB):
    rows = sorted(all_rows(db, Interview), key=lambda i: i.created_at, reverse=True)
    return [{**serialize(s), "expired": expired(s)} for s in rows]


class StartInput(BaseModel):
    mode: Literal["guided", "ai", "coding"]
    topic: Literal["dsa", "fundamentals", "oop", "dbms", "os", "networks", "project", "hr", "behavioral"]
    duration_minutes: int = Field(default=20, ge=5, le=120)
    problem_id: str | None = None


@router.post("/interviews", status_code=201)
def start(body: StartInput, db: DB):
    topic_id = body.topic
    if body.mode == "coding":
        selected = require(db, Problem, body.problem_id)
        topic = db.get(Topic, selected.topic)
        topic_id = topic.subject_id if topic else body.topic
        data = {"problem_id": body.problem_id, "messages": []}
    else:
        question = QUESTIONS[body.topic][0][0]
        if body.mode == "ai":
            question = ask(
                f"Act as a {body.topic} interviewer. Ask one focused opening question, without revealing the answer. Keep it concise.",
                "Start a personal practice interview.",
            )
        data = {"messages": [{"role": "interviewer", "content": question}], "answers": []}
    row = Interview(id=uid(), mode=body.mode, topic=topic_id, duration_minutes=body.duration_minutes, data=data)
    db.add(row)
    db.commit()
    return serialize(row)


class AnswerInput(BaseModel):
    answer: str = Field(min_length=1, max_length=12000)


@router.post("/interviews/{identity}/answer")
def answer(identity: str, body: AnswerInput, db: DB):
    session = require(db, Interview, identity)
    if session.status != "active" or expired(session):
        raise HTTPException(409, "This session is finished or its timer has expired. Finish it to save your review.")
    if session.mode == "coding":
        raise HTTPException(422, "Submit coding sessions from Code Lab")
    data = {**session.data, "messages": [*session.data["messages"], {"role": "you", "content": body.answer}]}
    if len(data["messages"]) >= 20:
        raise HTTPException(422, "Session limit reached. Finish this interview to review it.")
    if session.mode == "ai":
        import json

        followup = ask(
            f"You are a {session.topic} interviewer. Ask one concise follow-up based on the candidate's latest response. Probe one unsupported claim or an edge case. Do not score or reveal solutions yet.",
            json.dumps(data["messages"]),
        )
    else:
        bank = QUESTIONS[session.topic]
        text = body.answer.lower()
        missing = [term for term in bank[0][1] if term not in text]
        followup = (
            f"You haven't explicitly discussed '{missing[0]}'. Explain how it relates to your answer, with an example."
            if missing
            else bank[0][2]
        )
        if len(data["messages"]) >= 6:
            followup = "State a limitation of your approach, one edge case, and how you would verify your reasoning."
    data["messages"].append({"role": "interviewer", "content": followup})
    session.data = data
    db.commit()
    return serialize(session)


class Evaluation(BaseModel):
    summary: str
    correctness: int = Field(ge=0, le=100)
    communication: int = Field(ge=0, le=100)
    technical_accuracy: int = Field(ge=0, le=100)
    edge_cases: int = Field(ge=0, le=100)
    strengths: list[str]
    improvements: list[str]
    revision_topics: list[str]


@router.post("/interviews/{identity}/finish")
def finish(identity: str, db: DB):
    session = require(db, Interview, identity)
    if session.status != "active":
        return serialize(session)
    if session.mode == "coding":
        feedback = {"summary": "Session ended without an accepted coding submission.", "score": None}
    else:
        responses = [m["content"] for m in session.data["messages"] if m["role"] == "you"]
        if not responses:
            raise HTTPException(422, "Answer at least one question before finishing")
        text = " ".join(responses).lower()
        rubric = QUESTIONS[session.topic][0][1]
        covered = [w for w in rubric if w in text]
        missed = [w for w in rubric if w not in text]
        feedback = {
            "summary": "Guided reflection saved. Keyword coverage is a revision aid; it is not a correctness or hiring score.",
            "score": None,
            "covered": covered,
            "review": missed,
            "word_count": len(text.split()),
            "improvements": [
                "State your assumptions, work through a concrete example, and explain one limitation.",
                "Verify technical claims against a lesson or a working test case.",
            ],
        }
        if session.mode == "ai":
            import json

            evaluated = ask(
                "Evaluate this personal mock interview against explicit evidence. Scores are AI estimates, not verified assessment results. Give actionable strengths, improvements, and revision topics. Do not invent anything the candidate did not say.",
                json.dumps(session.data["messages"]),
                Evaluation,
            )
            feedback = {**evaluated.model_dump(), "source": "AI estimate · unverified"}
    session.data = {**session.data, "feedback": feedback}
    session.status = "completed"
    session.completed_at = now()
    record(db, "interview", f"Completed {session.topic} {session.mode} interview", reference=identity)
    db.commit()
    return serialize(session)


@router.post("/interviews/{identity}/submit")
def submit(identity: str, body: SubmitInput, db: DB):
    session = require(db, Interview, identity)
    if session.mode != "coding" or session.status != "active":
        raise HTTPException(409, "No active coding assessment")
    if expired(session):
        session.status = "completed"
        session.completed_at = now()
        session.data = {**session.data, "feedback": {"summary": "Time expired before submission.", "score": 0}}
        db.commit()
        raise HTTPException(409, "Assessment timer expired. Your project is still saved.")
    p = require(db, Problem, session.data["problem_id"])
    project = require(db, Project, body.project_id)
    result = judge(db, p, project)
    session.data = {**session.data, "last_result": result}
    if result.get("passed"):
        session.status = "completed"
        session.completed_at = now()
        session.data = {
            **session.data,
            "feedback": {
                "summary": "All judge tests passed within the assessment deadline. Complexity and communication were not graded.",
                "score": 100,
            },
        }
        record(db, "interview", "Passed timed coding assessment", topic=p.topic, reference=identity)
    db.commit()
    return result
